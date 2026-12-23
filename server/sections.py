"""Match documented section headings in the same corpus verified at startup."""

import re

TOPICS = {
    "preacher": [
        (
            r"matchmak|repmate|recommend|partner discovery",
            ("Partner discovery", "Online candidate", "Matcher implementation"),
        ),
        (
            r"deploy|scalab|hosting|infrastructure|cloud",
            ("Cloud deployment", "System architecture"),
        ),
        (
            r"auth|login|sign.in|security",
            ("Authentication and", "Consent, identity", "Session lifecycle"),
        ),
        (
            r"notification|realtime|real.time|socket",
            ("Notifications and", "Workout rooms"),
        ),
        (
            r"preacherai|lagertha|rag|knowledge graph",
            ("PreacherAI and", "Pinecone RAG", "Separate Neo4j"),
        ),
        (
            r"architecture|system design|backend|database",
            ("System architecture", "Main backend", "Technology stack"),
        ),
        (r"mobile|android|ios", ("Dedicated mobile", "Technology stack")),
        (
            r"web app|website|tech stack|technolog",
            ("Technology stack", "System architecture"),
        ),
        (
            r"overview|explain|tell me about|what is",
            ("Project overview", "Product capabilities"),
        ),
    ],
    "automark": [
        (
            r"sync|reconcil|integrity|backend|local storage|database",
            (
                "Backend, synchronization",
                "Conceptual architecture",
                "Offline-first design",
            ),
        ),
        (
            r"offline|connectivity|internet",
            (
                "Offline-first design",
                "Conceptual architecture",
                "Backend, synchronization",
            ),
        ),
        (r"test|impact|pilot", ("University testing",)),
        (r"privacy|security", ("Privacy and", "Backend, synchronization")),
        (
            r"architecture|recognition|facial|tech stack|technolog|deploy",
            ("Conceptual architecture", "Technology stack"),
        ),
        (
            r"overview|explain|tell me about|what is",
            ("Project identity", "Core features"),
        ),
    ],
}


def sections(rows, scope, question, project):
    matched = []
    for pattern, headings in TOPICS.get(scope, []):
        if re.search(pattern, question, re.IGNORECASE):
            matched.extend(headings)
            break
    if project == "2" and matched:
        matched.insert(0, "Dedicated mobile")
    evidence = []
    for heading in dict.fromkeys(matched):
        row = next(
            (r for r in rows if r["doc"] == scope and r["section"].startswith(heading)),
            None,
        )
        if row:
            evidence.append({k: row[k] for k in ("source", "section", "text")})
    return evidence[:3]
