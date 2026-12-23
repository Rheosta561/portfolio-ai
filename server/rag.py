import hashlib
import json
import re
import time
from pathlib import Path

from pinecone import Pinecone

from .config import ROOT, Settings

MODEL = "llama-text-embed-v2"
DOCS = {
    "profile": "01_Anubhav_Mishra_Profile.md",
    "preacher": "02_PreacherClan_Project (2).md",
    "automark": "03_AutoMark_Project.md",
}
PROJECTS = json.loads(Path(__file__).with_name("projects.json").read_text())
SCOPE = {"1": "preacher", "2": "preacher", "3": "nofone", "4": "automark"}


def chunks(path):
    text = re.sub(
        r"\A---\n.*?\n---\n", "", path.read_text(encoding="utf-8"), flags=re.DOTALL
    )
    heading = path.stem
    for section in re.split(r"(?m)(^#{1,4} .+$)", text):
        if section.startswith("#"):
            heading = section.lstrip("# ").strip()
            continue
        words = section.split()
        for start in range(0, len(words), 110):
            yield heading, " ".join(words[start : start + 135])
            if start + 135 >= len(words):
                break


class Store:
    def __init__(self, cfg, *, index=None):
        self.namespace = cfg.pinecone_namespace
        self.client = None
        if index is None:
            self.client = Pinecone(
                api_key=cfg.pinecone_api_key.get_secret_value(), timeout=10
            )
            index = (
                self.client.index(host=cfg.pinecone_index_host)
                if cfg.pinecone_index_host
                else self.client.index(name=cfg.pinecone_index_name)
            )
        self.db = index
        self.rows = corpus(ROOT)
        self.version = hashlib.sha256(
            (MODEL + json.dumps(self.rows)).encode()
        ).hexdigest()
        self.ids = [f"{self.version}:{i}" for i in range(len(self.rows))]

    def close(self):
        if self.client:
            self.db.close()
            self.client.close()

    def visible(self):
        return {
            entry.id
            for entry in self.db.documents.list(namespace=self.namespace, timeout=10)
        }

    def ready(self):
        return self.visible() == set(self.ids)

    def search(self, question, project):
        evidence = []
        if project:
            card = PROJECTS[project]
            evidence.append(
                {
                    "source": card["title"],
                    "section": "Portfolio card",
                    "text": json.dumps(card, ensure_ascii=False),
                }
            )
            if project == "3":
                return evidence
        scope = SCOPE.get(project)
        if not project and re.search(r"nofone", question, re.IGNORECASE):
            evidence.append(
                {
                    "source": "NofOne",
                    "section": "Portfolio card",
                    "text": json.dumps(PROJECTS["3"]),
                }
            )
        filters = {"version": {"$eq": self.version}}
        if scope:
            filters["doc"] = {"$eq": scope}
        hits = self.db.documents.search(
            namespace=self.namespace,
            score_by=[
                {"type": "embed", "field": "chunk_text", "query": question[:1000]}
            ],
            top_k=3 if project else 4,
            filter=filters,
            include_fields=["source", "section", "chunk_text"],
            timeout=10,
        ).matches
        for hit in hits:
            if hit.score is not None and hit.score >= 0.20:
                evidence.append(
                    {
                        "source": hit.get("source"),
                        "section": hit.get("section"),
                        "text": hit.get("chunk_text"),
                    }
                )
        return evidence


def corpus(root):
    rows = []
    for doc, filename in DOCS.items():
        source = {
            "profile": "Anubhav Mishra",
            "preacher": "Preacher Clan",
            "automark": "AutoMark",
        }[doc]
        parts = list(chunks(root / filename))
        if not parts:
            raise ValueError(f"Empty article: {filename}")
        for index, (section, text) in enumerate(parts):
            rows.append(
                {
                    "doc": doc,
                    "source": source,
                    "section": section,
                    "text": text,
                    "index": index,
                }
            )
    return rows


def seed(store):
    """One writer per immutable namespace. Resume interrupted writes without deleting records."""
    found = store.visible()
    if found.difference(store.ids):
        raise RuntimeError(
            "Namespace contains a different corpus or records are still propagating. Wait or choose a fresh PINECONE_NAMESPACE."
        )
    missing = [
        (key, row)
        for key, row in zip(store.ids, store.rows, strict=True)
        if key not in found
    ]
    for start in range(0, len(missing), 32):
        batch = missing[start : start + 32]
        documents = [
            {
                "_id": key,
                "chunk_text": f"{row['source']} — {row['section']}\n{row['text']}",
                "version": store.version,
                "source": row["source"],
                "section": row["section"],
                "doc": row["doc"],
            }
            for key, row in batch
        ]
        store.db.documents.upsert(
            documents=documents, namespace=store.namespace, timeout=30
        )
    for delay in (0, 1, 2, 4, 8, 12, 16):
        if delay:
            time.sleep(delay)
        if store.ready():
            return len(store.ids)
    raise RuntimeError(
        "Pinecone records are not fully visible yet. Retry the seed job before promotion."
    )


if __name__ == "__main__":
    settings = Settings()
    settings.validate_deployment(seed=True)
    store = Store(settings)
    try:
        print(f"Indexed {seed(store)} chunks from {len(DOCS)} articles")
    finally:
        store.close()
