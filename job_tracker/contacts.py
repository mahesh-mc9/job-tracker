"""
Pull every usable way of reaching a human out of a job description.

Priority order, best first:
    email > whatsapp/phone > linkedin profile > named person > company page
"""

import re
import urllib.parse

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# JD text often runs straight into the address ("...@rocketlab.com.This role...").
# Cut the address at the first real TLD so the trailing prose is dropped.
TLD_CUT = re.compile(
    r"^(.+?@[A-Za-z0-9.-]+?\.(?:co\.in|co\.uk|com|net|org|edu|gov|mil|int|"
    r"in|io|us|uk|de|fr|nl|se|ch|ca|au|sg|jp|ai|me|biz|info|dev|tech|solutions))",
    re.I,
)


def tidy_email(e):
    m = TLD_CUT.match(e)
    return (m.group(1) if m else e).rstrip(".,;:")


EMAIL_BLOCK = re.compile(
    r"(example\.com|sentry|\.png|\.jpg|\.gif|@2x|noreply|no-reply|donotreply|"
    r"domain\.com|yourcompany|licdn|linkedin\.com|w3\.org|schema\.org|"
    # not recruiters - legal / accessibility / accommodation inboxes.
    # Sending a CV to these is inappropriate and gets you nowhere.
    r"disabilit|accommodat|accomodat|accessibilit|^ada@|eeo|veteran|"
    r"privacy|legal|compliance|unsubscribe|webmaster|abuse|postmaster)",
    re.I,
)

# shared inboxes: real, but a named person is a better lead
GENERIC_LOCAL = re.compile(
    r"^(careers?|jobs?|hr[a-z_]*|ask[a-z]*|info|contact|enquir|inquir|recruit\w*|hiring|"
    r"talent|resume|cv|apply|support|admin|office|sales|team|people|staffing)",
    re.I,
)


def is_generic(email):
    return bool(GENERIC_LOCAL.match(email.split("@")[0]))


# Indian mobile / international; avoids matching years and PIN codes
PHONE_RE = re.compile(
    r"(?:(?:\+|00)?\s?(?:91|1|44|49)[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)\d{3}[\s.-]?\d{4}\b"
)
LI_PROFILE_RE = re.compile(r"linkedin\.com/in/([A-Za-z0-9\-_%]+)", re.I)

NAME_HINT = re.compile(
    r"(?:contact|reach out to|connect with|regards[,\s]+|thanks[,\s]+|write to|"
    r"share (?:your )?(?:cv|resume|profile) (?:to|with)|revert to|drop.*?to)\s+"
    r"(?:Mr\.?|Ms\.?|Mrs\.?)?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})",
    re.I,
)

NAME_STOP = {
    "us", "we", "you", "our", "the", "team", "hr", "careers", "career", "job",
    "jobs", "resume", "cv", "email", "mail", "support", "india", "recruiter",
    "recruitment", "hiring", "manager", "company", "please", "kindly", "thanks",
    "regards", "apply", "position", "role", "candidate", "profile", "details",
    "people", "group", "inc", "ltd", "llc", "technologies", "solutions", "systems",
}

# toll-free / switchboard numbers are useless as a recruiter contact
TOLLFREE_RE = re.compile(r"^(?:1)?(?:800|866|877|888|855|844|833)")

CAREER_URL_RE = re.compile(
    r"https?://(?!(?:www\.)?linkedin\.com)[A-Za-z0-9.\-]+\.[A-Za-z]{2,}(?:/[^\s,)\]]*)?"
)

DIRECT_WORDS = re.compile(
    r"(share your (?:cv|resume|profile)|send your (?:cv|resume)|drop your (?:cv|resume)|"
    r"mail your|email your|whatsapp|dm me|inbox me|contact us at|reach us at|"
    r"interested candidates|apply at|forward your)",
    re.I,
)


def company_slug(job_url, company):
    """LinkedIn company handle, derived from the job URL slug."""
    m = re.search(r"/jobs/view/(.+?)-at-(.+?)-\d+", job_url or "")
    if m:
        return m.group(2)
    return re.sub(r"[^a-z0-9]+", "-", (company or "").lower()).strip("-")


def clean_phones(text):
    out = []
    for p in PHONE_RE.findall(text):
        digits = re.sub(r"\D", "", p)
        if not (10 <= len(digits) <= 13) or re.match(r"^(19|20)\d{2}$", digits):
            continue
        if TOLLFREE_RE.match(digits):
            continue
        if digits not in [re.sub(r"\D", "", x) for x in out]:
            out.append(p.strip())
    return out[:3]


def extract(description, job_url="", company=""):
    """Return a dict of contact channels plus a directness score 0-100."""
    d = description or ""

    emails = []
    for raw in EMAIL_RE.findall(d):
        e = tidy_email(raw)
        if not EMAIL_BLOCK.search(e) and e.lower() not in [x.lower() for x in emails]:
            emails.append(e)

    phones = clean_phones(d)
    profiles = ["linkedin.com/in/" + u for u in dict.fromkeys(LI_PROFILE_RE.findall(d))][:3]

    comp_words = {w.lower() for w in re.findall(r"[A-Za-z]{3,}", company or "")}
    names = []
    for n in NAME_HINT.findall(d):
        n = " ".join(n.split())
        # must look like a real person's name: every word properly capitalised
        if not re.fullmatch(r"[A-Z][a-z]{1,}(?:\s[A-Z][a-z]{1,}){0,2}", n):
            continue
        toks = [w.lower() for w in n.split()]
        if any(w in NAME_STOP for w in toks):
            continue
        if any(w in comp_words for w in toks):   # company name, not a person
            continue
        if len(toks) == 1 and len(n) < 4:
            continue
        if n not in names:
            names.append(n)
    names = names[:3]

    careers = []
    for u in CAREER_URL_RE.findall(d):
        u = u.rstrip(".,);")
        host = urllib.parse.urlparse(u).netloc.lower()
        if any(k in host or k in u.lower() for k in ("career", "job", "hire", "recruit", "apply", "workday", "taleo", "smartr")):
            if u not in careers:
                careers.append(u)
    careers = careers[:2]

    slug = company_slug(job_url, company)
    company_page = f"https://www.linkedin.com/company/{slug}/people/" if slug else ""

    # ---- directness: how close does this get you to an actual human?
    if emails:
        # a named human beats a shared careers@ inbox
        personal = [e for e in emails if not is_generic(e)]
        if personal:
            score, method, handle = 100, "Email (personal)", personal[0]
            emails = personal + [e for e in emails if e not in personal]
        else:
            score, method, handle = 92, "Email (shared inbox)", emails[0]
    elif phones:
        score, method, handle = 85, "Phone / WhatsApp", phones[0]
    elif profiles:
        score, method, handle = 75, "LinkedIn profile", profiles[0]
    elif names:
        score, method, handle = 55, "Named person", names[0]
    elif careers:
        score, method, handle = 40, "Company career site", careers[0]
    else:
        score, method, handle = 15, "Apply button only", slug or "-"

    if DIRECT_WORDS.search(d) and score < 100:
        score += 8  # post is worded as an invitation to reach out directly

    return {
        "emails": emails,
        "phones": phones,
        "li_profiles": profiles,
        "contact_names": names,
        "career_urls": careers,
        "company_people_url": company_page,
        "company_slug": slug,
        "contact_method": method,
        "contact_handle": handle,
        "directness": min(score, 100),
        "invites_direct": bool(DIRECT_WORDS.search(d)),
    }
