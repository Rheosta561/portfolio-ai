import asyncio
import json
import logging
import time
from collections import OrderedDict
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from groq import RateLimitError
from pydantic import BaseModel, Field, TypeAdapter
from starlette.datastructures import UploadFile

from . import journey, telemetry
from .config import Settings
from .files import attachments
from .policy import Policy
from .rag import PROJECTS, Store
from .workflow import build, models


class Turn(BaseModel):
    question: str = Field(max_length=3000)
    answer: str = Field(max_length=4000)


history_schema = TypeAdapter(Annotated[list[Turn], Field(max_length=6)])
log = logging.getLogger("uvicorn.error")


def create(cfg=None, store=None, clients=None):
    cfg = cfg or Settings()
    limit = asyncio.Semaphore(cfg.max_concurrent)
    rates = OrderedDict()

    @asynccontextmanager
    async def lifespan(app):
        if store is None:
            cfg.validate_deployment()
        db = store or await asyncio.to_thread(Store, cfg)
        try:
            if not await asyncio.to_thread(db.ready):
                raise RuntimeError(
                    "Run uv run python -m server.rag before starting FastAPI"
                )
            engines = models(cfg) if clients is None else clients
            app.state.graph = build(db, Policy(), engines)
            app.state.ready = bool(engines)
            app.state.tracer = None
            if cfg.langfuse_public_key and cfg.langfuse_secret_key.get_secret_value():
                from langfuse import Langfuse

                app.state.tracer = Langfuse(
                    public_key=cfg.langfuse_public_key,
                    secret_key=cfg.langfuse_secret_key.get_secret_value(),
                    base_url=cfg.langfuse_base_url,
                )
            yield
        finally:
            if getattr(app.state, "tracer", None):
                await asyncio.to_thread(app.state.tracer.flush)
            if not store:
                db.close()

    app = FastAPI(title="Anubhav portfolio assistant", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in cfg.origins.split(",")],
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @app.get("/health")
    async def health():
        return {"status": "ok", "groq_configured": app.state.ready}

    @app.post(
        "/chat",
        openapi_extra={
            "requestBody": {
                "required": True,
                "content": {
                    "multipart/form-data": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "question": {"type": "string", "maxLength": 3000},
                                "history": {"type": "string", "default": "[]"},
                                "project": {
                                    "type": "string",
                                    "enum": ["", "1", "2", "3", "4", "codearc"],
                                },
                                "files": {
                                    "type": "array",
                                    "maxItems": 3,
                                    "items": {"type": "string", "format": "binary"},
                                },
                            },
                        }
                    }
                },
            }
        },
        response_class=StreamingResponse,
        description="Multipart question, optional project, history JSON and repeated files. Streams newline-delimited JSON.",
    )
    async def chat(request: Request):
        origin = request.headers.get("origin")
        if origin and origin not in [
            origin.strip() for origin in cfg.origins.split(",")
        ]:
            raise HTTPException(403, "Origin not allowed.")
        if not request.headers.get("content-type", "").startswith(
            "multipart/form-data"
        ):
            raise HTTPException(415, "Expected multipart form.")
        size = request.headers.get("content-length", "")
        if not size.isdecimal() or int(size) > 11 * 1024**2:
            raise HTTPException(413, "Upload limit exceeded or missing length.")
        ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        hits = [t for t in rates.pop(ip, []) if now - t < 60]
        rates[ip] = hits
        if len(rates) > 4096:
            rates.popitem(last=False)
        if len(hits) >= cfg.requests_per_minute or limit.locked():
            raise HTTPException(
                429, "Chat is busy right now. Please wait a minute and try again."
            )
        hits.append(now)
        await limit.acquire()
        try:
            async with request.form(
                max_files=3, max_fields=3, max_part_size=100000
            ) as form:
                question = form.get("question", "")
                project = form.get("project", "")
                if (
                    not isinstance(question, str)
                    or not isinstance(project, str)
                    or len(question) > 3000
                    or (project and project != "codearc" and project not in PROJECTS)
                ):
                    raise HTTPException(422, "Invalid question or project.")
                files = form.getlist("files")
                if (not question.strip() and not files) or not all(
                    isinstance(f, UploadFile) for f in files
                ):
                    raise HTTPException(422, "Add a question or attachment.")
                try:
                    history = history_schema.validate_json(form.get("history", "[]"))
                except (ValueError, TypeError):
                    raise HTTPException(422, "Invalid conversation history.")
                try:
                    documents = await attachments(files)
                except (ValueError, TimeoutError):
                    raise HTTPException(
                        422,
                        "Unreadable or oversized attachment. Use a supported image, text, DOCX or searchable PDF (up to 30 pages and 40,000 characters total).",
                    )
        except BaseException:
            limit.release()
            raise

        async def stream():
            metrics = {"journey": journey.relevant(question, project)}
            span = telemetry.begin(app.state.tracer) if metrics["journey"] else None
            token = telemetry.stats.set(metrics)
            first = None
            outcome = "disconnected"
            try:
                async with asyncio.timeout(cfg.timeout_seconds):
                    async for event in app.state.graph.astream(
                        {
                            "question": question.strip()
                            or "Review the attached material in relation to this portfolio.",
                            "project": project,
                            "documents": documents,
                            "history": [t.model_dump() for t in history],
                        },
                        stream_mode="custom",
                    ):
                        if event["type"] == "delta" and first is None:
                            first = round(1000 * (time.monotonic() - now))
                        outcome = event.get("reason", event["type"])
                        yield json.dumps(event, ensure_ascii=False) + "\n"
            except Exception as exc:  # noqa: BLE001 - never expose provider or parser diagnostics to visitors
                outcome = type(exc).__name__
                yield (
                    json.dumps(
                        {
                            "type": "error",
                            "message": "The AI provider is experiencing high traffic. Please wait a minute and try again."
                            if isinstance(exc, RateLimitError)
                            else "The assistant could not finish. Please retry shortly.",
                        }
                    )
                    + "\n"
                )
            finally:
                limit.release()
                metrics.update(
                    outcome=outcome,
                    first_delta_ms=first,
                    total_ms=round(1000 * (time.monotonic() - now)),
                )
                telemetry.stats.reset(token)
                telemetry.finish(metrics, span)
                log.info(
                    "chat outcome=%s first_delta_ms=%s total_ms=%d",
                    outcome,
                    first,
                    1000 * (time.monotonic() - now),
                )

        return StreamingResponse(
            stream(),
            media_type="application/x-ndjson",
            headers={
                "Cache-Control": "no-store",
                "X-Accel-Buffering": "no",
                "X-Content-Type-Options": "nosniff",
            },
        )

    return app


app = create()
