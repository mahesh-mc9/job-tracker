"""Shared parsing for public LinkedIn listing cards."""
import html
import re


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
