"""
Notice when the scraper has quietly stopped working.

LinkedIn will change their markup eventually. When they do, the regexes stop
matching, the run returns nothing, and - without this - you simply stop
receiving files with no idea why. Silence is the dangerous failure mode,
because it looks exactly like "no new jobs today".

Every check that fails is reported to Telegram, so a break is loud.
"""

from datetime import datetime
from html import escape
from .settings import P

# a run returning less than this share of the recent norm is suspicious
LOW_YIELD_RATIO = 0.4
# if this share of fetched jobs have no description, detail parsing is broken
EMPTY_DESC_RATIO = 0.5
# if this share have no company/title, card parsing is broken
EMPTY_FIELD_RATIO = 0.3


def _baseline(history):
    recent = [h.get("found_this_run", 0) for h in history[-5:] if h.get("found_this_run")]
    if not recent:
        return 0
    recent.sort()
    return recent[len(recent) // 2]


def check(scraped, history, listings_count=None):
    """
    Return (ok, [problems]). `scraped` is the enriched job list from this run.

    Distinguishes the failure shapes so the alert says what actually broke:
      - nothing at all           -> search endpoint or network
      - cards without fields     -> list markup changed
      - cards without text       -> detail markup changed
      - far fewer than usual     -> rate limiting or partial block
    """
    problems = []
    n = len(scraped)

    if n == 0:
        problems.append(
            "Scrape returned ZERO jobs. The search endpoint or the result markup "
            "has probably changed, or the network/IP is blocked.")
        return False, problems

    blank_fields = sum(1 for j in scraped if not j.get("title") or not j.get("company"))
    if blank_fields / n > EMPTY_FIELD_RATIO:
        problems.append(
            f"{blank_fields}/{n} jobs have no title or company - the search-result "
            "markup has changed, parse_cards() needs updating.")

    blank_desc = sum(1 for j in scraped if not (j.get("description") or "").strip())
    if blank_desc / n > EMPTY_DESC_RATIO:
        problems.append(
            f"{blank_desc}/{n} jobs have no description - the job-detail markup has "
            "changed, parse_detail() needs updating.")

    base = _baseline(history)
    if base and n < LOW_YIELD_RATIO * base:
        problems.append(
            f"Only {n} jobs found; recent runs averaged about {base}. "
            "Likely rate limiting or a partial block.")

    # contacts are the whole point - if they vanish entirely, extraction broke
    if n > 200:
        with_contact = sum(1 for j in scraped if j.get("emails") or j.get("phones"))
        if with_contact == 0:
            problems.append(
                "No contact details found in ANY job this run - contact extraction "
                "has probably broken.")

    return (not problems), problems


def report(problems, run_at=None):
    when = run_at or datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"🔴 <b>{escape(P.name)} scraper problem</b> — {when}", ""]
    lines += [f"• {p}" for p in problems]
    lines += ["", "Check the run output for details. "
                  "Check <code>update_log.txt</code> on the laptop."]
    return "\n".join(lines)
