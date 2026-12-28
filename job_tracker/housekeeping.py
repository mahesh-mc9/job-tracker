"""
Keep the project healthy over years of unattended running.

Without this the store grows without bound (hundreds of MB parsed twice a day),
daily workbooks pile up, and logs never stop growing.

Three jobs:
  compact_master() - drop bulky text from long-expired jobs, keep the metadata
  prune_files()    - delete daily workbooks older than KEEP_DAILY_DAYS
  trim_logs()      - cap log files at MAX_LOG_MB, keeping the newest lines
"""

import os
import re
import time
from datetime import datetime

from .settings import P

HERE = P.data_dir

KEEP_DAILY_DAYS = P.keep_daily_days   # daily workbooks older than this go
DROP_TEXT_AFTER = P.drop_text_after_days  # days expired before text is dropped
MAX_LOG_MB = P.max_log_mb

# fields safe to discard once a job is long dead; everything derived from them
# (role, relevance, yoe, contacts) has already been stored alongside
BULKY = ("description", "exp_snippet")

STAMP = "%Y-%m-%d %H:%M:%S"


def _age_days(stamp):
    if not stamp:
        return None
    try:
        return (datetime.now() - datetime.strptime(str(stamp)[:19], STAMP)).days
    except ValueError:
        return None


def compact_master(master):
    """
    Strip descriptions from jobs that have been Expired a long time.

    Their derived fields are already computed and kept, so the sheets are
    unaffected; only re-deriving from raw text is lost, which is not something
    you would do for a job that closed three months ago.
    """
    freed, touched = 0, 0
    for job in master.values():
        if job.get("status") != "Expired" or job.get("text_dropped"):
            continue
        age = _age_days(job.get("expired_at") or job.get("last_seen"))
        if age is None or age < DROP_TEXT_AFTER:
            continue
        for f in BULKY:
            if job.get(f):
                freed += len(job[f])
                job[f] = ""
        job["text_dropped"] = True
        touched += 1
    return touched, freed


def prune_files(keep_days=KEEP_DAILY_DAYS):
    """Delete old daily workbooks. The master workbook is never touched."""
    cutoff = time.time() - keep_days * 86400
    removed, bytes_freed = 0, 0
    pat = re.compile(rf"^{re.escape(P.daily_prefix)}_\d{{4}}-\d{{2}}-\d{{2}}_(AM|PM)\.xlsx$")
    for name in os.listdir(HERE):
        if not pat.match(name):
            continue
        path = os.path.join(HERE, name)
        try:
            if os.path.getmtime(path) < cutoff:
                bytes_freed += os.path.getsize(path)
                os.remove(path)
                removed += 1
        except OSError:
            pass
    return removed, bytes_freed


def trim_logs(max_mb=MAX_LOG_MB):
    """Keep the newest half of any log that has grown past the cap."""
    trimmed = []
    for name in os.listdir(HERE):
        if not (name.endswith(".log") or name.endswith("_log.txt")
                or name == "digest_history.txt"):
            continue
        path = os.path.join(HERE, name)
        try:
            if os.path.getsize(path) <= max_mb * 1024 * 1024:
                continue
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
            keep = lines[len(lines) // 2:]
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"--- trimmed {datetime.now():%Y-%m-%d %H:%M}, "
                        f"older half dropped ---\n")
                f.writelines(keep)
            trimmed.append(name)
        except OSError:
            pass
    return trimmed


def run(master=None, verbose=True):
    """Do all housekeeping. Returns a short summary dict."""
    out = {}
    if master is not None:
        n, freed = compact_master(master)
        out["compacted_jobs"] = n
        out["text_freed_mb"] = round(freed / 1e6, 2)
    removed, freed_b = prune_files()
    out["daily_files_removed"] = removed
    out["file_mb_freed"] = round(freed_b / 1e6, 2)
    out["logs_trimmed"] = trim_logs()
    if verbose:
        print(f"  housekeeping   : compacted {out.get('compacted_jobs', 0)} jobs "
              f"(-{out.get('text_freed_mb', 0)} MB), removed {removed} old daily files "
              f"(-{out['file_mb_freed']} MB)")
    return out
