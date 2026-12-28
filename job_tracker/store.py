"""
Persistent job store. Merges each scrape run into a master file so the same
workbook keeps growing instead of being replaced, and every job carries the
date+time it was first and last seen.
"""

import json
from .user_columns import USER_FIELDS
import os
from datetime import datetime

from .settings import P

HERE = P.data_dir
MASTER = os.path.join(HERE, "master_jobs.json")
HISTORY = os.path.join(HERE, "run_history.json")

STAMP = "%Y-%m-%d %H:%M:%S"


def _load(path, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default


def load_master():
    return _load(MASTER, {})


def load_history():
    return _load(HISTORY, [])


def save_master(master):
    with open(MASTER, "w", encoding="utf-8") as f:
        json.dump(master, f, ensure_ascii=False, indent=1)


def merge(scraped, run_at=None):
    """
    Fold a fresh scrape into the master store.

    Returns (master, stats). Jobs already known keep their first_seen and get a
    refreshed last_seen; jobs absent from this run are marked Expired but never
    deleted, so the sheet stays a complete history.
    """
    run_at = run_at or datetime.now().strftime(STAMP)
    master = load_master()
    seen_now = set()
    new_ids = []

    for job in scraped:
        jid = job["job_id"]
        seen_now.add(jid)
        if jid in master:
            prev = master[jid]
            job.update({k: prev[k] for k in USER_FIELDS if k in prev})
            job["first_seen"] = prev.get("first_seen", run_at)
            job["times_seen"] = prev.get("times_seen", 1) + 1
            job["is_new"] = False
        else:
            job["first_seen"] = run_at
            job["times_seen"] = 1
            job["is_new"] = True
            new_ids.append(jid)
        job["last_seen"] = run_at
        job["status"] = "Open"
        master[jid] = job

    # A rate-limited run returns a fraction of the catalogue. Expiring
    # everything it missed would wrongly bury hundreds of live jobs, so only
    # trust the expiry pass when the run looks complete.
    # Baseline off the median of recent runs, not the all-time max: one
    # unusually large sweep must not permanently flag every later run as
    # partial, which would disable expiry for good and leave closed jobs
    # showing as Open forever.
    hist_prev = load_history()
    recent = [h.get("found_this_run", 0) for h in hist_prev[-5:] if h.get("found_this_run")]
    if recent:
        recent.sort()
        baseline = recent[len(recent) // 2]
    else:
        baseline = 0
    trust_expiry = (not baseline) or len(scraped) >= 0.5 * baseline

    # anything previously known but missing from this run
    expired = 0
    for jid, job in master.items():
        if jid not in seen_now:
            job["is_new"] = False
            if trust_expiry and job.get("status") != "Expired":
                job["status"] = "Expired"
                job["expired_at"] = run_at
            if job.get("status") == "Expired":
                expired += 1

    stats = {
        "run_at": run_at,
        "found_this_run": len(scraped),
        "new_jobs": len(new_ids),
        "total_tracked": len(master),
        "expired_total": expired,
        "partial_run": not trust_expiry,
        "with_email": sum(1 for j in master.values() if j.get("emails")),
        "direct_leads": sum(1 for j in master.values() if j.get("directness", 0) >= P.direct_reach_score),
    }

    with open(MASTER, "w", encoding="utf-8") as f:
        json.dump(master, f, ensure_ascii=False, indent=1)

    hist = load_history()
    hist.append(stats)
    with open(HISTORY, "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, indent=1)

    return master, stats
