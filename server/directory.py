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
PUBLIC_EMAIL = "manubhav731@gmail.com"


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
    # Only match a complete personal-contact request. Named project support
    # questions and requests for project links stay with the selected card.
    contact = re.sub(
        r"^(?:is |how (?:can|do|could|should) (?:i|we) |where can i |i (?:want|need) to |best way to )",
        "",
        q,
    )
    contact = re.sub(r"\b(?:him|with|for|to)\b *", "", contact).strip()
    if re.fullmatch(
        r"(?:(?:public|professional|business) )?"
        r"(?:contact(?:s| info(?:rmation)?| details?| options?| channels?)?|"
        r"reach(?: out)?|get in touch|connect|email(?: address| id)?|e mail|(?:linkedin|github)(?: profile| link)?|contact links|email and (?:linkedin|github)(?: and github)?(?: links)?)",
        contact,
    ):
        return [
            f"Email: {PUBLIC_EMAIL}",
            f"LinkedIn: {LINKS['LinkedIn']}",
            f"GitHub: {LINKS['GitHub']}",
        ], ["Anubhav Mishra — Professional links"]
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
