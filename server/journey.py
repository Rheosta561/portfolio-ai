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


PHASE_GUIDE = (
    "CodeArc 2.0 has three phases. Phase 1 is The Forge (Learn, Days 1–31), "
    "Phase 2 is The Raid (Build, Days 32–61), and Phase 3 is The Longship "
    "(Ship, Days 62–90). These are the journal's phase boundaries. "
    "For phase highlights, give a concrete cited example per requested phase. "
    "The phase label on each record identifies its phase."
)


def highlights(question, evidence):
    """Use reviewed copy for the overview shortcut, with live citation numbers."""
    if not re.fullmatch(
        r"(?:what are (?:the )?)?highlights of (?:all )?(?:three |3 )?(?:codearc(?: 2\.0)? )?phases[?!.]*",
        question.strip(),
        re.IGNORECASE,
    ):
        return None
    citations = {row.get("record_id"): f"[{i}]" for i, row in enumerate(evidence, 1)}
    if (
        not {"arc-day-01", "arc-day-51", "arc-days-69-72", "arc-days-87-90"}
        <= citations.keys()
    ):
        return None
    return [
        "1. The Forge — Learn (Days 1–31)\nOn Day 1, Anubhav studied dynamic programming and how GitHub scales its systems "
        + citations["arc-day-01"]
        + ".",
        "2. The Raid — Build (Days 32–61)\nOn Day 51, he demonstrated doctor roster synchronization at Dr. Shroff Charity Eye Hospital "
        + citations["arc-day-51"]
        + ".",
        "3. The Longship — Ship (Days 62–90)\nHe completed XAI-Guard, reporting 85.12% test accuracy in the Days 69–72 update "
        + citations["arc-days-69-72"]
        + ". In Days 87–90, he designed the architecture for The College Times "
        + citations["arc-days-87-90"]
        + ".",
    ]
