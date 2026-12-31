"""The source stays outside the image. Runtime reads only the dedicated namespace."""

import argparse
import hashlib
import json
import re
import time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .config import ROOT, Settings
from .rag import MODEL, Store

SOURCE = "CodeArc_2_0_RAG.jsonl"
NS = "codearc_2_0"
PROJECTS = {
    "preacher-clan": r"preacher\s*clan|lagertha|thrud|ravenspeak|repmate",
    "eyezen": r"eyezen|hospital|roster",
    "ledgar": r"legal|ledgar",
    "xai-guard": r"xai[ -]?guard|leukemia|grad.cam|shap|lime|c-nmc",
    "nofone": r"n[ -]?of[ -]?one",
    "portfolio-ai": r"portfolio (?:ai|assistant)",
    "tct": r"\btct\b|college times|vidya",
    "llm-efficiency": r"quantiz|zeroqat|llama 3|opencode|opt-125m",
    "lure-rag": r"lure[ -]?rag|rerank",
}
DOMAINS = {
    "fitness": r"cardio|triceps|chest|workout|fitness|legs|strength training|hiit|calisthenics",
    "dsa": r"leetcode|potd|algorithm|graphs?|dsa|dynamic programming|number theory",
    "devops": r"devops|ci/cd|jenkins|kubernetes|docker|cloud|deployment",
    "research": r"research|experiment|evaluation|classification|paper|quantiz|grad-cam|lime",
    "ai": r"\bai\b|llm|agent|rag|classifier|langgraph|gpt|neural|langfuse|guardrails",
    "system-design": r"system design|architecture|distributed|scaling|gateway|microservice|queue",
    "engineering": r"engineering|api|backend|app|system|devops|react|database",
}
PHASES = ["The Forge", "The Raid", "The Longship"]
GAPS = {11, *range(13, 34), 37, 38, 39}
GROUPS = [(69, 72), (73, 77), (78, 82), (83, 86), (87, 90)]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: str
    title: str = Field(min_length=1)
    text: str = Field(min_length=1)
    days: list[int]
    status: str = Field(min_length=1)
    series: Literal["CodeArc 2.0"]
    year: Literal[2026]
    subject: Literal["Anubhav Mishra"]


def phase(d):
    return PHASES[0 if d < 32 else 1 if d < 62 else 2]


def tags(text, patterns):
    return [key for key, pattern in patterns.items() if re.search(pattern, text, re.IGNORECASE)]


def documents(lines):
    records = {}
    for line in lines:
        r = Record.model_validate_json(line)
        name = r.id
        a, b = (r.days[0], r.days[-1]) if r.days else (0, 0)
        if r.days:
            if (
                not 1 <= a <= b <= 90
                or r.days != list(range(a, b + 1))
                or name != (f"Day {a:02}" if a == b else f"Days {a}-{b}")
            ):
                raise ValueError("Invalid journal range")
        elif not re.fullmatch("Project 0[1-9]", name):
            raise ValueError("Unknown project")
        summary = re.sub(r" for [^ ]+@[^ ]+", ".", r.text)
        if re.search(
            r"@|gsk_|sk-[a-z0-9]{12}|private key|password\s*[:=]|secret\s*[:=]",
            summary + r.title + r.status,
            re.IGNORECASE,
        ):
            raise ValueError("Review sensitive record before indexing")
        body = r.title + " " + summary
        projects = tags(body, PROJECTS)
        if not a:
            projects.insert(0, list(PROJECTS)[int(name[-1]) - 1])
        for key, days in {
            "preacher-clan": [3, 7, 34, 35, 36, 47, 52, 55, 56, 62, 63, 64, 65, 87],
            "eyezen": [48, 49, 50, 51],
            "ledgar": [43, 44, 45],
            "xai-guard": [66, 67, 68, 69],
        }.items():
            if a in days:
                projects.append(key)
        doc = {
            "_id": "arc-" + name.lower().replace(" ", "-"),
            "chunk_text": f"CodeArc 2.0 — {name}: {r.title}\n{summary}",
            "source": SOURCE,
            "title": r.title,
            "record": name,
            "status": r.status,
            "series": r.series,
            "subject": r.subject,
            "year": r.year,
            "day_start": a,
            "day_end": b,
            "phase": phase(a) if a else "Project",
            "projects": sorted(set(projects)) or ["general"],
            "domains": tags(body, DOMAINS) or ["engineering"],
            "document_type": "engineering_journal" if a else "project_summary",
        }
        links = re.findall(r"https?://[^\s;]+", summary)
        if links:
            doc["references"] = [l.rstrip(".") for l in links]
        if name in records and records[name] != doc:
            raise ValueError("Conflicting record ID")
        records[name] = doc
    return list(records.values())


def retry(fn):
    for i in range(4):
        try:
            return fn()
        except Exception:
            if i == 3:
                raise
            time.sleep(2**i)


def ingest(store, docs):
    if store.namespace == NS:
        raise ValueError("Choose a separate portfolio namespace")
    info = store.client.indexes.describe(Settings().pinecone_index_name)
    emb = info.schema.fields["chunk_text"].embed
    if (
        emb.model != MODEL
        or info.dimension != 1024
        or emb.dimension != 1024
        or info.host.removeprefix("https://")
        != Settings().pinecone_index_host.removeprefix("https://").rstrip("/")
    ):
        raise ValueError("Index host, dimension or embedding model mismatch")
    db = store.db.documents

    def ids():
        return {v.id for v in db.list(namespace=NS, timeout=15)}

    existing = retry(ids)
    expected = {d["_id"] for d in docs}
    if existing - expected:
        raise ValueError("Unrecognized CodeArc namespace contents")
    pending = [d for d in docs if d["_id"] not in existing]
    for i in range(0, len(pending), 16):
        batch = pending[i : i + 16]
        retry(lambda batch=batch: db.upsert(documents=batch, namespace=NS, timeout=30))
    for delay in [0, 1, 2, 4, 8, 16]:
        time.sleep(delay)
        if retry(ids) == expected:
            return len(pending)
    raise RuntimeError("Index propagation incomplete")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--source", type=Path, default=ROOT / SOURCE)
    args = parser.parse_args()
    lines = args.source.read_text().splitlines()
    docs = documents(lines)
    days = [
        day
        for d in docs
        if d["day_start"]
        for day in range(d["day_start"], d["day_end"] + 1)
    ]
    if sorted(days) != sorted(set(range(1, 91)) - GAPS) or len(docs) != 57:
        raise ValueError("Unexpected coverage")
    report = {
        "namespace": NS,
        "records": len(docs),
        "duplicates": len(lines) - len(docs),
        "days": len(days),
        "sha256": hashlib.sha256(json.dumps(docs, sort_keys=True).encode()).hexdigest(),
        "dry_run": not args.apply,
    }
    if args.apply:
        cfg = Settings()
        cfg.validate_deployment(seed=True)
        store = Store(cfg)
        try:
            report["inserted"] = ingest(store, docs)
        finally:
            store.close()
    print(json.dumps(report))
