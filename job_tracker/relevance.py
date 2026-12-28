"""Score listings against the active profile."""

from .settings import P

CORE = P.core_re            # the product itself, however it gets written
ECOSYSTEM = P.ecosystem_re  # tools only seen alongside it
CONTEXT = P.context_re  # the broader domain - supportive, not proof


def score(title, description=""):
    """Return a score from 0 to 100 and a profile verdict."""
    t = title or ""
    d = description or ""
    both = f"{t}\n{d}"

    # these patterns contain groups, so count with finditer not findall
    in_title = bool(CORE.search(t))
    core_hits = sum(1 for _ in CORE.finditer(d))
    eco_hits = len({m.group(0).lower() for m in ECOSYSTEM.finditer(d)})
    context_hits = sum(1 for _ in CONTEXT.finditer(both))

    s = 0
    if in_title:
        s += 55
    s += min(core_hits, 8) * 5          # up to 40
    s += min(eco_hits, 4) * 6           # up to 24
    s += min(context_hits, 6) * 2           # up to 12
    s = min(s, 100)

    # A domain-engineering title that merely mentions the product is someone who
    # USES it, not someone who builds or runs it. Only applies when the product
    # is absent from the title.
    tool_user = (not in_title and P.tool_user_re is not None
                 and P.tool_user_re.search(t))

    if in_title or core_hits >= 3:
        verdict = P.verdict_core
    elif tool_user and (core_hits >= 1 or eco_hits >= 2):
        verdict = P.verdict_tool_user
    elif core_hits >= 1 or eco_hits >= 2:
        verdict = P.verdict_jd
    elif context_hits >= 2:
        verdict = P.verdict_adjacent
    else:
        verdict = P.verdict_unrelated
    return s, verdict


def enrich(job):
    s, v = score(job.get("title", ""), job.get("description", ""))
    job["relevance"] = s
    job["relevance_verdict"] = v
    return job


def is_relevant(job, include_adjacent=None):
    """Relevant enough for the main sheets. Defaults come from profile.json."""
    v = job.get("relevance_verdict")
    if include_adjacent is None:
        return v in P.relevant_verdicts
    if v in (P.verdict_core, P.verdict_jd):
        return True
    return include_adjacent and v in (P.verdict_adjacent, P.verdict_tool_user)
