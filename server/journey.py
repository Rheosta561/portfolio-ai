"""CodeArc routing and constrained retrieval from the journal namespace."""

import re

from .codearc import DOMAINS, GAPS, NS, PHASES, PROJECTS, tags

DAY = re.compile(
    r"\bdays?\s*0*(\d{1,3})(?:\s*(?:-|–|to|through)\s*(\d{1,3}))?\b", re.IGNORECASE
)
SIGNAL = re.compile(
    r"code\s*arc|\b(?:forge|raid|longship|zeroqat|xai.guard|lure.rag|tct|eyezen|thrud|ravenspeak|ledgar|quantization|college times)\b",
    re.IGNORECASE,
)


def relevant(q, project):
    return bool(
        SIGNAL.search(q)
        or DAY.search(q)
        or (
            project == "codearc"
            and not re.search(
                r"internship|qualification|cgpa|qualcomm|education|contact info|job description",
                q,
                re.IGNORECASE,
            )
        )
    )


def lookup(store, q, prior=""):
    filters = {}
    match = DAY.search(q)
    selected = next(
        (
            name
            for i, name in enumerate(PHASES, 1)
            if name[4:].lower() in q.lower()
            or re.search(rf"\bphase\s*(?:{i}|{'i' * i})\b", q, re.IGNORECASE)
        ),
        None,
    )
    projects = tags(q, PROJECTS)
    domains = tags(q, DOMAINS)
    if (
        not match
        and not selected
        and not projects
        and prior
        and re.search(
            r"\b(it|this|that|those|there|more|results|limitations)\b", q, re.IGNORECASE
        )
    ):
        match = DAY.search(prior)
        projects = tags(prior, PROJECTS)
    if match:
        a = int(match[1])
        b = int(match[2] or a)
        if not 1 <= a <= b <= 90:
            return (
                [],
                "CodeArc 2.0 covers Days 1–90. Please choose a day in that range.",
            )
        if all(day in GAPS for day in range(a, b + 1)):
            return (
                [],
                f"Detailed entry unavailable for {match[0]}. The journal has no recovered notes for that period.",
            )
        filters.update(day_start={"$lte": b}, day_end={"$gte": a})
    else:
        if selected:
            filters["phase"] = {"$eq": selected}
        if projects:
            filters["projects"] = {"$in": projects}
        elif domains:
            filters["domains"] = {"$in": domains}
    if not filters and re.search(
        r"overview|accomplish|journey|evolv|highlights|all three phases|90.days|about codearc|^codearc",
        q,
        re.IGNORECASE,
    ):
        filters["record"] = {"$in": ["Day 01", "Day 51", "Days 69-72", "Days 87-90"]}
    results = store.db.documents.search(
        namespace=NS,
        score_by=[{"type": "embed", "field": "chunk_text", "query": q[:900]}],
        filter=filters or None,
        top_k=6,
        include_fields=[
            "record",
            "title",
            "chunk_text",
            "status",
            "phase",
            "day_start",
        ],
        timeout=10,
    ).matches
    rows = []
    for hit in results:
        rows.append(
            {
                "source": "CodeArc 2.0",
                "section": hit.get("record") + ": " + hit.get("title"),
                "text": hit.get("phase")
                + " · "
                + hit.get("status")
                + " · "
                + hit.get("chunk_text"),
                "record_id": hit.id,
            }
        )
    if not rows:
        return (
            [],
            "No matching CodeArc record was found. Try another day, project or phase.",
        )
    return rows[:4], None
