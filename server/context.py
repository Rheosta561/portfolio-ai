"""Resolve project references locally, without an extra model request."""

import re

from .rag import PROJECTS

NAMES = {
    "1": r"\b(?:preacher\s*clan|repmate|preacherai|lagertha)\b",
    "3": r"\bnof\s*one\b",
    "4": r"\bauto\s*mark\b",
}
PROFILE = r"\b(?:qualcomm|internships?|cgpa|education|university|career|resume|résumé|his experience|his skills|professional experience|about anubhav)\b"


def resolve(question, current):
    q = question.lower()
    matches = [key for key, pattern in NAMES.items() if re.search(pattern, q)]
    if len(matches) > 1:
        return ""
    if matches and matches[0] != "1":
        return matches[0]
    if matches or current in {"1", "2"}:
        if re.search(r"\b(?:mobile|android|ios|react native)\b", q) and not re.search(
            r"\bweb\b", q
        ):
            return "2"
        if re.search(r"\bweb(?:site)?\b", q):
            return "1"
        if matches:
            return current if current in {"1", "2"} else "1"
    if re.search(PROFILE, q):
        return ""
    return current


PROMPTS = {
    "1": [
        "How does RepMate matchmaking work?",
        "How was it deployed?",
        "What about the mobile app?",
    ],
    "2": [
        "What powers the mobile app?",
        "How do notifications work?",
        "What about the web app?",
    ],
    "3": ["What can users track?", "How does it use AI?", "What’s the tech stack?"],
    "4": [
        "How does offline attendance work?",
        "How are records synchronized?",
        "How was it tested?",
    ],
}


def suggestions(project, question):
    return [
        s
        for s in PROMPTS.get(project, [])
        if s.casefold() != question.strip().casefold()
    ][:3]


def catalog_prompts():
    return ["Explain " + card["title"] for card in PROJECTS.values()]
