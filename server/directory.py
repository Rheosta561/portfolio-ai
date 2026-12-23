"""Exact portfolio listings, independent of vector ranking and chat history."""

import re

from .config import ROOT
from .rag import DOCS, PROJECTS


def public_links():
    profile = (ROOT / DOCS["profile"]).read_text(encoding="utf-8")
    line = next(
        line for line in profile.splitlines() if line.startswith("Professional links:")
    )
    return dict(re.findall(r"(GitHub|LinkedIn|LeetCode): (https://[^\s;]+)", line))


LINKS = public_links()


def listing(question, project):
    q = " ".join(re.findall(r"[\w]+", question.casefold()))
    q = re.sub(r"^(?:please |can you |could you |please can you )+", "", q)
    q = re.sub(
        r"^(?:list|tell me about|tell me|show me|show|give me|share|summarise|summarize|what are|what s|what) ",
        "",
        q,
    )
    q = re.sub(
        r"\b(?:anubhav(?: mishra)?(?: s)?|his|your|the|all|of|me|please)\b *", "", q
    ).strip()
    if project and q == "project":
        return None
    if re.fullmatch(
        r"(?:(?:featured|portfolio|main|important|personal|recent) )?projects?(?: list| overview| links| has he (?:done|built|made|worked on)| he (?:built|made|has done|worked on))?",
        q,
    ):
        lines = []
        sources = []
        for i, card in enumerate(PROJECTS.values(), 1):
            summary = card["description"].split(". ", 1)[0].rstrip(".")
            lines.append(f"{i}. {card['title']} — {summary}.\n{card['liveUrl']}")
            sources.append(f"{card['title']} — Portfolio card")
        return lines, sources
    if re.fullmatch(
        r"(?:(?:important|public|professional|social|social media|profile|contact|useful) )?(?:links?|profiles|socials|handles)",
        q,
    ) and (not project or q not in {"links", "link"}):
        return [f"{name}: {url}" for name, url in LINKS.items()], [
            "Anubhav Mishra — Professional links"
        ]
    return None
