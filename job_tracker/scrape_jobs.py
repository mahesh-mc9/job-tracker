"""Collect public LinkedIn listings and cache details for the active profile."""

import html
import json
import os
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from .settings import P

HERE = P.data_dir
RAW_CACHE = os.path.join(HERE, "raw_jobs.json")

UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
}

LIST_URL = (
    "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    "?keywords={kw}&location={loc}&start={start}"
)
DETAIL_URL = "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{jid}"


KEYWORDS = P.keywords
KEYWORDS_LITE = P.keywords_lite
DEEP_LOCATIONS = P.deep_locations
WIDE_LOCATIONS = P.wide_locations
MAX_PAGES = P.max_pages
MAX_PAGES_WIDE = P.max_pages_wide
DEAD_PAGES = P.dead_pages
REQ_DELAY = P.req_delay
WORKERS = P.workers


def get(url, tries=4):
    """Fetch a URL, backing off on rate limits. Returns text or None."""
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 999, 503):
                time.sleep(2 * (attempt + 1) + random.random())
                continue
            if e.code == 404:
                return None
            return None
        except Exception:
            time.sleep(1 + attempt)
    return None


def strip_html(fragment):
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>", "\n", t, flags=re.I)
    t = re.sub(r"</(p|li|div|h\d)>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t ]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()


# ---------------------------------------------------------------- list pages

CARD_ID = re.compile(r'data-entity-urn="urn:li:jobPosting:(\d+)"')


def parse_cards(page_html):
    """Return list of dicts from a guest search results page."""
    out = []
    chunks = page_html.split("<li>")
    for c in chunks:
        m = CARD_ID.search(c)
        if not m:
            continue
        jid = m.group(1)
        title = re.search(r'class="[^"]*base-search-card__title[^"]*"[^>]*>(.*?)</', c, re.S)
        comp = re.search(r'class="[^"]*base-search-card__subtitle[^"]*"[^>]*>.*?>(.*?)</a>', c, re.S)
        if not comp:
            comp = re.search(r'class="[^"]*base-search-card__subtitle[^"]*"[^>]*>(.*?)</', c, re.S)
        loc = re.search(r'class="[^"]*job-search-card__location[^"]*"[^>]*>(.*?)</', c, re.S)
        dt = re.search(r'datetime="([\d-]+)"', c)
        link = re.search(r'href="(https://[^"?]*/jobs/view/[^"?]*)', c)
        out.append(
            {
                "job_id": jid,
                "title": strip_html(title.group(1)) if title else "",
                "company": strip_html(comp.group(1)) if comp else "",
                "location": strip_html(loc.group(1)) if loc else "",
                "posted": dt.group(1) if dt else "",
                "url": link.group(1) if link else f"https://www.linkedin.com/jobs/view/{jid}",
            }
        )
    return out


def _sweep(locations, keywords, max_pages, seen, rows, verbose=True):
    """Walk one tier of locations. Mutates `seen` and `rows`."""
    for loc in locations:
        loc_start = len(rows)
        for kw in keywords:
            dead = 0
            for page in range(max_pages):
                url = LIST_URL.format(
                    kw=urllib.parse.quote(kw),
                    loc=urllib.parse.quote(loc),
                    start=page * 10,
                )
                page_html = get(url)
                if not page_html:
                    break
                cards = parse_cards(page_html)
                if not cards:
                    break

                new = 0
                for c in cards:
                    if c["job_id"] in seen:
                        continue
                    seen.add(c["job_id"])
                    c["search_region"] = loc
                    c["search_keyword"] = kw
                    rows.append(c)
                    new += 1

                time.sleep(random.uniform(*REQ_DELAY))
                # Pages that add nothing are pure cost. Two in a row means this
                # keyword is exhausted for this location - move on.
                if new == 0:
                    dead += 1
                    if dead >= DEAD_PAGES:
                        break
                else:
                    dead = 0
        if verbose:
            print(f"  {loc:24} +{len(rows) - loc_start:4} new   (total {len(rows)})", flush=True)
    return rows


def collect_listings(verbose=True):
    seen, rows = set(), []
    if verbose:
        print(f" Deep sweep: {len(DEEP_LOCATIONS)} locations x {len(KEYWORDS)} keywords")
    _sweep(DEEP_LOCATIONS, KEYWORDS, MAX_PAGES, seen, rows, verbose)
    if verbose:
        print(f"\n Worldwide sweep: {len(WIDE_LOCATIONS)} locations x {len(KEYWORDS_LITE)} keywords")
    _sweep(WIDE_LOCATIONS, KEYWORDS_LITE, MAX_PAGES_WIDE, seen, rows, verbose)
    return rows


# ------------------------------------------------------------------- details

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# junk emails that are boilerplate, not recruiter contacts
EMAIL_BLOCK = re.compile(
    r"(example\.com|sentry|linkedin\.com|@2x|\.png|\.jpg|noreply|no-reply|domain\.com)", re.I
)

YEAR_PATTERNS = [
    re.compile(r"(\d{1,2})\s*(?:\+|plus)\s*(?:to\s*\d{1,2}\s*)?year", re.I),
    re.compile(r"(\d{1,2})\s*(?:-|–|to)\s*(\d{1,2})\s*\+?\s*year", re.I),
    re.compile(r"(?:minimum|min\.?|at least|atleast|over)\s*(?:of\s*)?(\d{1,2})\s*\+?\s*year", re.I),
    re.compile(r"(\d{1,2})\s*\+?\s*(?:years|yrs)", re.I),
]

SKILL_TERMS = P.skill_terms


def parse_experience(text):
    """Return (min_years:int|None, raw_snippet:str)."""
    best, snippet = None, ""
    for pat in YEAR_PATTERNS:
        for m in pat.finditer(text):
            try:
                v = int(m.group(1))
            except (ValueError, IndexError):
                continue
            if not (0 < v <= 30):          # ignore "2025", "100+"
                continue
            ctx = text[max(0, m.start() - 60): m.end() + 40]
            # skip company-age / product-version noise
            if re.search(r"(founded|since|established|version)", ctx, re.I):
                continue
            if best is None or v < best:
                best, snippet = v, re.sub(r"\s+", " ", ctx).strip()
        if best is not None:
            break
    return best, snippet


def parse_detail(jid):
    page = get(DETAIL_URL.format(jid=jid))
    if not page:
        return None
    m = re.search(r'show-more-less-html__markup[^>]*>(.*?)</div>', page, re.S)
    desc = strip_html(m.group(1)) if m else ""
    crit = [strip_html(c) for c in re.findall(r'description__job-criteria-text[^>]*>(.*?)</', page, re.S)]
    emails = []
    for e in EMAIL_RE.findall(desc):
        if not EMAIL_BLOCK.search(e) and e.lower() not in [x.lower() for x in emails]:
            emails.append(e)
    yrs, snip = parse_experience(desc)
    skills = [s for s in SKILL_TERMS if re.search(re.escape(s), desc, re.I)]
    return {
        "description": desc,
        "seniority": crit[0] if len(crit) > 0 else "",
        "employment_type": crit[1] if len(crit) > 1 else "",
        "job_function": crit[2] if len(crit) > 2 else "",
        "industries": crit[3] if len(crit) > 3 else "",
        "emails": emails,
        "min_years": yrs,
        "exp_snippet": snip,
        "skills": skills,
    }


def scrape_all(verbose=True, workers=WORKERS):
    """
    Full scrape, contact extraction included. Returns a list of job dicts.

    Descriptions already held in the master store are reused instead of being
    re-downloaded, and whatever remains is fetched in parallel. A second run
    therefore costs a fraction of the first.
    """
    import concurrent.futures as cf

    from . import contacts
    from . import store

    if verbose:
        print("Step 1  Collecting job listings (public guest endpoints, no login)...")
    listings = collect_listings(verbose)

    known = store.load_master()
    cached, to_fetch = [], []
    for job in listings:
        prev = known.get(job["job_id"])
        if prev and prev.get("description"):
            for f in ("description", "seniority", "employment_type",
                      "job_function", "industries", "min_years", "exp_snippet",
                      "skills"):
                if f in prev:
                    job[f] = prev[f]
            cached.append(job)
        else:
            to_fetch.append(job)

    if verbose:
        print(f"  -> {len(listings)} unique jobs "
              f"({len(cached)} already cached, {len(to_fetch)} to download)")
        print(f" Step 2  Fetching {len(to_fetch)} descriptions with {workers} workers...")

    done = [0]

    def work(job):
        d = parse_detail(job["job_id"])
        done[0] += 1
        if verbose and done[0] % 250 == 0:
            print(f"  {done[0]}/{len(to_fetch)} fetched", flush=True)
        if not d:
            return None
        job.update(d)
        return job

    fetched = []
    if to_fetch:
        with cf.ThreadPoolExecutor(max_workers=workers) as ex:
            for r in ex.map(work, to_fetch):
                if r:
                    fetched.append(r)

    enriched = cached + fetched
    for job in enriched:
        job.update(contacts.extract(
            job.get("description", ""), job.get("url", ""), job.get("company", "")))

    with open(RAW_CACHE, "w", encoding="utf-8") as f:
        json.dump(enriched, f, ensure_ascii=False, indent=1)
    if verbose:
        print(f"  -> {len(enriched)} jobs ready "
              f"({len(cached)} reused, {len(fetched)} downloaded)")
    return enriched


def main():
    jobs = scrape_all()
    print(f"  -> cached {len(jobs)} jobs to {RAW_CACHE}")
    print("Use python run_update.py for a full search and workbook update.")


if __name__ == "__main__":
    main()
