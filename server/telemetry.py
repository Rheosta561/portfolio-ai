"""Optional metadata-only observations. No prompts, answers, files or user IDs."""

import logging
from contextvars import ContextVar
from time import perf_counter

stats = ContextVar("journey_metrics", default=None)
logger = logging.getLogger("uvicorn.error")


def mark(**values):
    data = stats.get()
    if data is not None:
        data.update(values)


def elapsed(start):
    return round((perf_counter() - start) * 1000)


def begin(client):
    if client:
        try:
            return client.start_observation(name="portfolio.codearc")
        except Exception:  # noqa: BLE001 - optional telemetry
            logger.warning("CodeArc tracing unavailable")
    return None


def finish(data, span):
    if data.get("route") not in ("codearc", "combined") and not data.get("journey"):
        return
    logger.info("codearc %s", data)
    if not span:
        return
    try:
        span.update(metadata=data)
        span.end()
    except Exception:  # noqa: BLE001 - optional telemetry
        logger.warning("CodeArc trace export unavailable")
