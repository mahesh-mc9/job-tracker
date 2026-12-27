"""
One entry point for the scheduled run.

    scrape -> extract contacts -> merge into master (with date+time) -> rebuild Excel

Safe to run twice a day: jobs already seen keep their original first-seen stamp,
get a refreshed last-seen, and only genuinely new postings are flagged NEW.
"""

import sys
import traceback
from datetime import datetime

import build_excel
import daily_excel
import digest
import healthcheck
import housekeeping
import scrape_jobs as scraper
from settings import P
import runlock
import store
import telegram_send
import window


def main(force=False):
    # Triggered on logon as well as on a timer, because a powered-off laptop
    # cannot be woken. This keeps it to the intended two runs a day.
    go, why = window.should_run(force=force)
    if not go:
        print(f"Skipping this run: {why}")
        return 0

    got, why = runlock.acquire()
    if not got:
        print(f"Skipping this run: {why}")
        return 0

    try:
        return _run()
    finally:
        runlock.release()


def _run():
    started = datetime.now()
    print(f"Profile: {P.path} | Output: {P.data_dir}")
    print(f"{P.name} job update  |  {started:%Y-%m-%d %H:%M:%S}")
    print("=" * 62)

    try:
        jobs = scraper.scrape_all()
    except Exception:
        traceback.print_exc()
        print("Scrape failed; master workbook left untouched.")
        telegram_send.send_message(healthcheck.report(
            ["The scrape raised an exception and did not finish. "
             "See update_log.txt for the traceback."],
            started.strftime("%Y-%m-%d %H:%M")))
        return 1

    # A silent stop is the dangerous failure: it looks like a quiet day.
    ok, problems = healthcheck.check(jobs, store.load_history())
    if not ok:
        for p in problems:
            print(f"  HEALTH: {p}")
        telegram_send.send_message(
            healthcheck.report(problems, started.strftime("%Y-%m-%d %H:%M")))
        if not jobs:
            return 1

    master, stats = store.merge(jobs, run_at=started.strftime(store.STAMP))

    hk = housekeeping.run(master)
    if hk.get("compacted_jobs"):
        store.save_master(master)

    build_excel.main()

    # reload: build_excel folds your workbook edits back into the store
    master = store.load_master()
    print()
    print(digest.write(master, stats))

    # ---- daily snapshot -> Telegram (master workbook stays on this machine)
    try:
        dstats = daily_excel.build(master, run_at=started)
        cap = daily_excel.caption(dstats, stats, master)
        ok, msg = telegram_send.send_document(dstats["path"], cap)
        if msg == telegram_send.DISABLED:
            print(f"  telegram       : {msg}")
        else:
            print(f"  telegram       : {'sent' if ok else 'FAILED'} - {msg}")
        if not ok and msg != telegram_send.DISABLED:
            telegram_send.send_message(
                "Job update ran, but the file could not be sent: " + msg)
    except Exception:
        traceback.print_exc()
        print("  telegram       : skipped (daily build failed)")

    mins = (datetime.now() - started).total_seconds() / 60
    print("-" * 62)
    print(f"  found this run : {stats['found_this_run']}")
    print(f"  NEW jobs       : {stats['new_jobs']}")
    print(f"  total tracked  : {stats['total_tracked']}")
    print(f"  with email     : {stats['with_email']}")
    print(f"  direct leads   : {stats['direct_leads']}")
    print(f"  elapsed        : {mins:.1f} min")
    return 0


if __name__ == "__main__":
    # --force ignores the once-per-window guard
    sys.exit(main(force="--force" in sys.argv))
