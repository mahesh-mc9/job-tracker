"""
Plain-text digest of what a run actually turned up.

Written to latest_digest.txt and appended to digest_history.txt, so you can see
today's new leads without opening the workbook.
"""

import os
from datetime import datetime

from .settings import P

HERE = P.data_dir
LATEST = os.path.join(HERE, "latest_digest.txt")
ARCHIVE = os.path.join(HERE, "digest_history.txt")


def build(master, stats):
    from . import relevance
    jobs = [j for j in master.values() if relevance.is_relevant(relevance.enrich(j))]
    new = [j for j in jobs if j.get("is_new")]
    new_direct = sorted(
        [j for j in new if j.get("directness", 0) >= P.direct_reach_score],
        key=lambda j: -j.get("directness", 0),
    )
    open_direct = [j for j in jobs if j.get("status") == "Open" and j.get("directness", 0) >= P.direct_reach_score]
    unapplied = [j for j in open_direct if not j.get("applied")]

    L = []
    L.append("=" * 66)
    L.append(f"{P.name} JOB DIGEST  -  {stats.get('run_at', datetime.now())}")
    L.append("=" * 66)
    if stats.get("partial_run"):
        L.append("!! PARTIAL RUN - fewer results than usual, expiry checks skipped.")
    L.append(f"{stats.get('found_this_run', 0)} jobs seen this run, "
             f"{stats.get('new_jobs', 0)} of them new. "
             f"{stats.get('total_tracked', 0)} tracked overall.")
    L.append(f"{len(open_direct)} open leads you can contact directly; "
             f"{len(unapplied)} not applied to yet.")
    L.append("")

    if new_direct:
        L.append(f"--- {len(new_direct)} NEW LEAD(S) YOU CAN CONTACT DIRECTLY ---")
        for j in new_direct[:25]:
            yrs = j.get("min_years")
            L.append(f"  [{j.get('directness')}] {j.get('title', '')[:52]}")
            L.append(f"        {j.get('company', '')[:34]}  |  {j.get('location', '')[:28]}"
                     f"  |  {yrs if yrs is not None else 'n/s'} yrs")
            L.append(f"        {j.get('contact_method', '')}: "
                     f"{(j.get('emails') or j.get('phones') or [j.get('contact_handle', '-')])[0]}")
            L.append(f"        {j.get('url', '')}")
            L.append("")
    else:
        L.append("--- No new directly-contactable leads this run. ---")
        L.append("")

    other_new = [j for j in new if j.get("directness", 0) < P.direct_reach_score]
    if other_new:
        L.append(f"--- {len(other_new)} other new posting(s), apply-button only ---")
        for j in other_new[:15]:
            L.append(f"  {j.get('title', '')[:46]:46} {j.get('company', '')[:24]}")
        if len(other_new) > 15:
            L.append(f"  ... and {len(other_new) - 15} more")
        L.append("")
    return "\n".join(L)


def write(master, stats):
    text = build(master, stats)
    with open(LATEST, "w", encoding="utf-8") as f:
        f.write(text)
    with open(ARCHIVE, "a", encoding="utf-8") as f:
        f.write(text + "\n\n")
    return text
