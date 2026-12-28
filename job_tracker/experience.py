"""
Read the years-of-experience requirement out of a job description.

Returns a clean display string for its own column ("4-6 yrs", "3+ yrs",
"5 yrs", "Not stated") plus the numeric bounds for filtering.

Derived at build time from the cached description, so changing the rules here
only needs a workbook rebuild - no re-scraping.
"""

import re

# Anything matching these near a number means it is not an experience figure.
NOISE = re.compile(
    r"(founded|since|established|anniversary|version|Tc\s*\d|release|"
    r"year[- ]end|fiscal|per year|/year|a year|last year|this year|"
    r"years old|age of|warranty|contract of|notice period|full[- ]time education|years full time|educational qualification)",
    re.I,
)
# strong signal that a number really is the experience requirement
EXP_WORD = re.compile(r"(experience|exp\b|exposure|working|hands[- ]on|background)", re.I)

RANGE_RE = re.compile(
    r"(\d{1,2})\s*(?:\+)?\s*(?:-|–|—|to|and)\s*(\d{1,2})\s*\+?\s*(?:\+)?\s*"
    r"(?:years?|yrs?|y\b)", re.I)
PLUS_RE = re.compile(r"(\d{1,2})\s*(?:\+|plus)\s*(?:years?|yrs?|y\b)", re.I)
MIN_RE = re.compile(
    r"(?:minimum|min\.?|at\s*least|atleast|over|more than|no less than|"
    r"upwards of)\s*(?:of\s*)?(\d{1,2})\s*\+?\s*(?:years?|yrs?)", re.I)
PLAIN_RE = re.compile(r"(\d{1,2})\s*(?:years?|yrs?)\s*(?:of\s*)?", re.I)
MAX_RE = re.compile(r"(?:up\s*to|below|less than|under|max\.?|maximum)\s*(\d{1,2})\s*\+?\s*(?:years?|yrs?)", re.I)


def _ok(v):
    return isinstance(v, int) and 0 < v <= 40


def _ctx(text, start, end, pad=70):
    return text[max(0, start - pad): end + pad]


def parse(description):
    """
    Return (min_years, max_years, display_text).

    Prefers figures sitting next to the word 'experience'; falls back to any
    plausible year figure if none of them do.
    """
    d = description or ""
    if not d:
        return None, None, "Not stated"

    best = None          # (score, min, max, kind)

    def consider(m, lo, hi, kind, base):
        # lo is None for "up to N years" - a ceiling with no floor
        if lo is not None and not _ok(lo):
            return
        if hi is not None and not _ok(hi):
            return
        if lo is None and hi is None:
            return
        if lo is not None and hi is not None and hi < lo:
            return
        ctx = _ctx(d, m.start(), m.end())
        if NOISE.search(ctx):
            return
        score = base + (40 if EXP_WORD.search(ctx) else 0)
        score -= m.start() / max(len(d), 1) * 5      # earlier mentions win ties
        nonlocal best
        if best is None or score > best[0]:
            best = (score, lo, hi, kind)

    for m in RANGE_RE.finditer(d):
        consider(m, int(m.group(1)), int(m.group(2)), "range", 100)
    for m in MIN_RE.finditer(d):
        consider(m, int(m.group(1)), None, "min", 90)
    for m in PLUS_RE.finditer(d):
        consider(m, int(m.group(1)), None, "plus", 85)
    for m in MAX_RE.finditer(d):
        consider(m, None, int(m.group(1)), "max", 95)
    for m in PLAIN_RE.finditer(d):
        consider(m, int(m.group(1)), None, "plain", 50)

    if not best:
        return None, None, "Not stated"

    _, lo, hi, kind = best
    if kind == "range":
        return lo, hi, f"{lo}-{hi} yrs"
    if kind == "max":
        return None, hi, f"up to {hi} yrs"
    if kind in ("min", "plus"):
        return lo, None, f"{lo}+ yrs"
    return lo, None, f"{lo} yrs"


def enrich(job):
    """Attach yoe fields to a job dict, reusing the cached description."""
    lo, hi, text = parse(job.get("description", ""))
    job["yoe_min"] = lo
    job["yoe_max"] = hi
    job["yoe_text"] = text
    # This parser is authoritative: overwrite whatever the scraper guessed,
    # including clearing it when only a ceiling was stated ("up to 8 years").
    job["min_years"] = lo
    return job
