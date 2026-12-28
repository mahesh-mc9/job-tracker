"""Adapters for public job listings. Keep provenance and direct links."""
import json
import re
import time
from functools import lru_cache
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from job_tracker.cards import parse_cards, strip_html

SOURCES = ("Jobicy", "Arbeitnow", "LinkedIn")
URLS = {
    "Jobicy": "https://jobicy.com/api/v2/remote-jobs?count=100",
    "Arbeitnow": "https://www.arbeitnow.com/api/job-board-api",
}


def fetch(url):
    req = Request(url, headers={"User-Agent": "MCScout/1.0 (personal job search)"})
    with urlopen(req, timeout=18) as response:
        return response.read(10_000_000).decode("utf-8", "replace")


@lru_cache(maxsize=6)
def recent(source, period):
    data = json.loads(fetch(URLS[source]))
    return data["jobs" if source == "Jobicy" else "data"]


def salary(text):
    """Conservative annual lower bound. Never convert across currencies."""
    match = re.search(
        r"(USD|EUR|GBP|INR|[$€£₹])\s*([\d,]+(?:\.\d+)?)\s*([kK]?)\b", text, re.I)
    if not match:
        return 0, ""
    unit, amount, suffix = match.groups()
    try:
        amount = int(float(amount.replace(",", "")) * (1000 if suffix else 1))
    except (ValueError, OverflowError):
        return 0, ""
    if not 10000 <= amount <= 100000000 or re.search(
            r"/\s*(mo|hr|hour|month)|per (hour|month)", text[match.end():match.end()+30], re.I):
        return 0, ""
    return amount, {"€": "EUR", "£": "GBP", "₹": "INR", "$": "USD"}.get(unit, unit.upper())


def make(source, uid, title, company, location, url, description="", remote=False):
    if not title or not url or urlsplit(url).scheme != "https":
        return None
    pay, currency = salary(title + " " + description)
    return dict(id=source + ":" + str(uid), source=source, title=title[:200],
                company=(company or "Unknown company")[:150], location=(location or "")[:200],
                url=url, description=description[:5000],
                remote=bool(remote or re.search(r"\bremote\b", title+" "+location, re.I)),
                pay=pay, currency=currency)


def linkedin(roles, places, step):
    """Stream results so cancellation or a rate limit preserves earlier matches."""
    for role in roles:
        for place in places or ["Worldwide"]:
            if not step():
                return
            query = urlencode(dict(keywords=role, location=place, start=0))
            page = fetch("https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?" + query)
            for card in parse_cards(page):
                job = make("LinkedIn", card["job_id"], card["title"], card["company"],
                           card["location"], card["url"])
                if job:
                    yield job
            time.sleep(1)


def search(source, roles, places):
    if source == "LinkedIn":
        return list({j["id"]: j for j in linkedin(roles, places, lambda: True)}.values())

    jobs = []
    for item in recent(source, int(time.time() // 900)):
        if source == "Jobicy":
            job = make(source, item["id"], item["jobTitle"], item["companyName"],
                       item.get("jobGeo") or "Worldwide", item["url"],
                       strip_html(item.get("jobDescription") or ""), True)
            if job and item.get("annualSalaryMin") and item.get("salaryCurrency"):
                job.update(pay=int(float(item["annualSalaryMin"])), currency=item["salaryCurrency"])
        else:
            job = make(source, item["slug"], item["title"], item["company_name"],
                       item.get("location") or "", item["url"], strip_html(item.get("description") or ""),
                       item.get("remote"))
        if not job:
            continue
        text = (job["title"] + " " + job["description"]).casefold()
        location = job["location"].casefold() + (" remote" if job["remote"] else "")
        if any(r.casefold() in text for r in roles) and (
                not places or any(p.casefold() in location for p in places)):
            jobs.append(job)
    return jobs
