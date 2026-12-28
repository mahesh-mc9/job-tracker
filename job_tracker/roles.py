"""Classify by title first, then by description frequency."""

import re

from .settings import P

# (label, title patterns, description fallback patterns) - from profile.json
RULES = P.role_rules

SENIORITY = [
    ("Intern / Fresher", r"\b(intern|trainee|fresher|graduate|entry[- ]level|apprentice)\b"),
    ("Principal / Staff", r"\b(principal|staff|distinguished|fellow)\b"),
    ("Lead", r"\b(lead|leader)\b"),
    ("Manager+", r"\b(manager|head|director|vp|chief)\b"),
    ("Senior", r"\b(senior|sr\.?|iii|iv)\b"),
    ("Mid", r"\b(ii|mid)\b"),
]


def _hit(patterns, text):
    return any(re.search(p, text, re.I) for p in patterns)


def role_of(title, description=""):
    """Return the role family label for a posting."""
    # Titles carry req-ids and punctuation ("Developer_102385", "Engineer(Data)")
    # which break \b anchors, so split them into clean tokens first.
    t = " " + re.sub(r"[^\w+#.]+", " ", (title or "").lower().replace("_", " ")) + " "
    for label, title_pats, _ in RULES:
        if _hit(title_pats, t):
            return label
    d = (description or "")[:2500]
    scored = []
    for label, _, desc_pats in RULES:
        if not desc_pats:
            continue
        n = sum(len(re.findall(p, d, re.I)) for p in desc_pats)
        if n:
            scored.append((n, label))
    if scored:
        return max(scored)[1]
    return P.role_fallback


def seniority_of(title):
    t = " " + (title or "").lower().replace("_", " ") + " "
    for label, pat in SENIORITY:
        if re.search(pat, t, re.I):
            return label
    return "Not specified"


def enrich(job):
    job["role_type"] = role_of(job.get("title", ""), job.get("description", ""))
    job["title_seniority"] = seniority_of(job.get("title", ""))
    return job
