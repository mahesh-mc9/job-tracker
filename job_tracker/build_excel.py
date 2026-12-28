"""
Build the master Excel workbook from master_jobs.json.

The same file is rewritten every run, so the workbook accumulates history:
each job carries first-seen / last-seen date+time, a times-seen counter, and a
status of Open or Expired. Nothing is ever dropped.
"""

import os
import re
from datetime import date, datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

from . import experience
from . import geo
from . import relevance
from . import roles
from . import store
from . import user_columns

from .settings import P

HERE = P.data_dir
OUT = os.path.join(HERE, P.master_workbook)
MIN_COUNTRY_ROWS = P.min_country_rows   # smaller markets pool into "Other Countries"
MIN_ROLE_ROWS = P.min_role_rows         # families below this get no sheet

HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(color="FFFFFF", bold=True, size=11)
F_EMAIL = PatternFill("solid", fgColor="C6EFCE")   # email present
F_DIRECT = PatternFill("solid", fgColor="FFF2CC")  # some direct channel
F_NEW = PatternFill("solid", fgColor="DDEBF7")     # new this run
F_EXPIRED = Font(color="A6A6A6", italic=True)
LINK_FONT = Font(color="0563C1", underline="single", size=10)
THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

COLS = [
    ("#", 5), ("Priority", 9), ("Job Title", 36), ("Company", 26),
    ("YOE Required", 13), ("Role Type", 24), ("Relevance", 18),
    # --- yours to fill in; preserved across every rebuild ---
    ("Applied", 9), ("Applied On", 12), ("Response", 14), ("Notes", 30),
    # --- everything below is written by the scraper ---
    ("New", 6), ("Status", 9),
    ("Location", 24), ("Region", 12),
    ("Min Exp", 8), ("Experience (as stated)", 38),
    ("Seniority", 16), ("Type", 13),
    ("Contact Method", 18), ("Contact Email", 28), ("Phone / WhatsApp", 18),
    ("Username / Profile", 30), ("Named Contact", 18), ("Reach Score", 11),
    ("Key Skills", 34), ("Posted", 11), ("Days Live", 10),
    ("First Seen", 18), ("Last Seen", 18), ("Seen", 6),
    ("Reposts", 9), ("Apply Link", 18), ("Company HR Page", 20),
    ("Keyword", 20), ("Job ID", 14),
]

IDX = {name: i + 1 for i, (name, _) in enumerate(COLS)}
WRAP_COLS = {IDX["Notes"], IDX["Job Title"], IDX["Company"], IDX["Location"],
             IDX["Experience (as stated)"], IDX["Key Skills"]}
USER_FILL = PatternFill("solid", fgColor="FCE4D6")  # your columns, visually distinct


def stars(score):
    if score >= 90:
        return "★★★"
    if score >= 70:
        return "★★"
    if score >= 40:
        return "★"
    return "-"


def days_live(posted):
    try:
        return (date.today() - datetime.strptime(posted, "%Y-%m-%d").date()).days
    except (ValueError, TypeError):
        return ""


def username_of(j):
    """Best non-email identity: LinkedIn handle, then person name, then company handle."""
    if j.get("li_profiles"):
        return j["li_profiles"][0]
    if j.get("contact_names"):
        return j["contact_names"][0]
    if j.get("career_urls"):
        return j["career_urls"][0][:60]
    return "@" + (j.get("company_slug") or "-")


def style_header(ws):
    for c, (name, width) in enumerate(COLS, 1):
        cell = ws.cell(row=1, column=c, value=name)
        cell.fill, cell.font = HDR_FILL, HDR_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(c)].width = width
    ws.row_dimensions[1].height = 32
    ws.freeze_panes = "E2"   # keeps #, Priority, Job Title, Company visible


def write_rows(ws, jobs, tag):
    style_header(ws)
    for i, j in enumerate(jobs, 1):
        r = i + 1
        yrs = j.get("min_years")
        emails = j.get("emails") or []
        score = j.get("directness", 0)
        expired = j.get("status") == "Expired"

        vals = [
            i, stars(score), j.get("title", ""), j.get("company", ""),
            j.get("yoe_text", "Not stated"), j.get("role_type", ""),
            j.get("relevance_verdict", ""),
            j.get("applied", ""), j.get("applied_on", ""),
            j.get("response", ""), j.get("notes", ""),
            "NEW" if j.get("is_new") else "", j.get("status", "Open"),
            j.get("location", ""), j.get("search_region", ""),
            yrs if yrs is not None else "n/s",
            (j.get("exp_snippet") or "")[:280] or "-",
            j.get("seniority", ""), j.get("employment_type", ""),
            j.get("contact_method", ""),
            ", ".join(emails) if emails else "-",
            ", ".join(j.get("phones", [])) or "-",
            username_of(j),
            ", ".join(j.get("contact_names", [])) or "-",
            score,
            ", ".join(j.get("skills", [])),
            j.get("posted", ""), days_live(j.get("posted", "")),
            j.get("first_seen", ""), j.get("last_seen", ""), j.get("times_seen", 1),
            j.get("reposts", 0) or "", "Open on LinkedIn", "Find HR",
            j.get("search_keyword", ""), j.get("job_id", ""),
        ]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(row=r, column=c, value=v)
            if cell.data_type == "f":
                cell.data_type = "s"
            cell.border = BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=c in WRAP_COLS)
            if expired:
                cell.font = F_EXPIRED

        if emails:
            for c in range(1, len(COLS) + 1):
                ws.cell(row=r, column=c).fill = F_EMAIL
        elif score >= P.direct_reach_score:
            for c in range(1, len(COLS) + 1):
                ws.cell(row=r, column=c).fill = F_DIRECT
        if j.get("is_new"):
            ws.cell(row=r, column=IDX["New"]).fill = F_NEW
            ws.cell(row=r, column=IDX["New"]).font = Font(bold=True, color="1F4E79", size=10)

        # your columns keep their own tint so they read as editable
        for h in ("Applied", "Applied On", "Response", "Notes"):
            ws.cell(row=r, column=IDX[h]).fill = USER_FILL

        if emails:
            ec = ws.cell(row=r, column=IDX["Contact Email"])
            ec.hyperlink = f"mailto:{emails[0]}?subject=Application%20-%20{j.get('title','')[:60]}"
            ec.font = LINK_FONT
        if j.get("url"):
            lc = ws.cell(row=r, column=IDX["Apply Link"])
            lc.hyperlink = j["url"]
            lc.font = LINK_FONT
        if j.get("company_people_url"):
            hc = ws.cell(row=r, column=IDX["Company HR Page"])
            hc.hyperlink = j["company_people_url"]
            hc.font = LINK_FONT

    ref = f"A1:{get_column_letter(len(COLS))}{max(len(jobs) + 1, 2)}"
    try:
        t = Table(displayName=f"tbl_{tag}", ref=ref)
        t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=False)
        ws.add_table(t)
    except ValueError:
        ws.auto_filter.ref = ref


def history_sheet(ws, hist):
    heads = ["Run #", "Run Date & Time", "Found This Run", "New Jobs",
             "Total Tracked", "With Email", "Direct Leads", "Expired"]
    widths = [8, 22, 16, 12, 14, 12, 14, 10]
    for c, (h, w) in enumerate(zip(heads, widths), 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.fill, cell.font = HDR_FILL, HDR_FONT
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = "A2"
    for i, h in enumerate(hist, 1):
        row = [i, h.get("run_at", ""), h.get("found_this_run", 0), h.get("new_jobs", 0),
               h.get("total_tracked", 0), h.get("with_email", 0),
               h.get("direct_leads", 0), h.get("expired_total", 0)]
        for c, v in enumerate(row, 1):
            ws.cell(row=i + 1, column=c, value=v).border = BORDER
    ws.row_dimensions[1].height = 30


def summary_sheet(ws, jobs, hist, by_country=None, collapsed=0, by_role=None, n_noise=0):
    ws.column_dimensions["A"].width = 44
    ws.column_dimensions["B"].width = 14
    r = 1

    def block(title, pairs):
        nonlocal r
        c = ws.cell(row=r, column=1, value=title)
        c.font = Font(bold=True, size=12, color="1F3864")
        r += 1
        for k, v in pairs:
            ws.cell(row=r, column=1, value=k).border = BORDER
            ws.cell(row=r, column=2, value=v).border = BORDER
            r += 1
        r += 1

    def top(key, n=15):
        d = {}
        for j in jobs:
            k = (j.get(key) or "").strip() or "(blank)"
            d[k] = d.get(k, 0) + 1
        return sorted(d.items(), key=lambda x: -x[1])[:n]

    openj = [j for j in jobs if j.get("status") == "Open"]
    email_j = [j for j in jobs if j.get("emails")]
    direct = [j for j in jobs if j.get("directness", 0) >= P.direct_reach_score]
    three = [j for j in jobs if j.get("min_years") is not None and j["min_years"] >= P.min_years]

    nostated = [j for j in jobs if j.get("min_years") is None]
    block("OVERVIEW", [
        ("Unique roles shown (duplicates collapsed)", len(jobs)),
        ("Duplicate postings folded away", collapsed),
        ("Currently open", len(openj)),
        (f"Explicitly asking {P.min_years}+ years", len(three)),
        ("Experience not stated in JD", len(nostated)),
        (f"Rows on the '{P.min_years}+ yrs' sheet (both of the above)", len(three) + len(nostated)),
        (f"Reachable directly (score {P.direct_reach_score}+)", len(direct)),
        ("With a contact email", len(email_j)),
        ("Total runs so far", len(hist)),
        ("Last run", hist[-1]["run_at"] if hist else "-"),
        ("Workbook generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    ])
    methods = {}
    for j in jobs:
        m = j.get("contact_method", "?")
        methods[m] = methods.get(m, 0) + 1
    block("HOW YOU CAN REACH THEM", sorted(methods.items(), key=lambda x: -x[1]))
    block("SEARCH QUALITY", [
        ("Kept after relevance filtering", len(jobs)),
        ("Dropped as unrelated search noise", n_noise),
    ])
    if by_role:
        block("ROLES", sorted(((r, len(v)) for r, v in by_role.items()), key=lambda x: -x[1]))
        yoe = {}
        for j in jobs:
            yoe[j.get("yoe_text", "Not stated")] = yoe.get(j.get("yoe_text", "Not stated"), 0) + 1
        block("YEARS OF EXPERIENCE ASKED", sorted(yoe.items(), key=lambda x: -x[1])[:18])
    if by_country:
        block("JOBS BY COUNTRY", sorted(
            ((c, len(v)) for c, v in by_country.items()), key=lambda x: -x[1]))
        block("DIRECT-REACH LEADS BY COUNTRY", sorted(
            ((c, sum(1 for j in v if j.get("directness", 0) >= P.direct_reach_score))
             for c, v in by_country.items()), key=lambda x: -x[1])[:20])
    block("TOP COMPANIES", top("company"))
    block("TOP LOCATIONS", top("location"))


def _norm(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def collapse_duplicates(jobs):
    """
    Staffing firms repost the same role over and over. Collapse each set to a
    single row so the sheet never shows the same job twice.

    The survivor is the instance with a real contact (falling back to the
    freshest posting), but it inherits the earliest first_seen so you can still
    see how long the role has been circulating. `reposts` records how many
    copies were folded in. Nothing is deleted from master_jobs.json - this only
    affects what gets displayed.
    """
    groups = {}
    for j in jobs:
        key = (
            _norm(j.get("title")),
            _norm(j.get("company")),
            _norm((j.get("location") or "").split(",")[0]),
        )
        if not key[0] or not key[1]:
            key = ("id", j.get("job_id"))      # can't group safely; keep as-is
        groups.setdefault(key, []).append(j)

    unique, collapsed = [], 0
    for members in groups.values():
        if len(members) == 1:
            members[0]["reposts"] = 0
            unique.append(members[0])
            continue
        best = max(members, key=lambda x: (
            x.get("status") == "Open",
            x.get("directness") or 0,
            x.get("posted") or "",
        ))
        best["reposts"] = len(members) - 1
        best["first_seen"] = min(
            (m.get("first_seen") for m in members if m.get("first_seen")),
            default=best.get("first_seen", ""),
        )
        # if the survivor has no contact but a sibling does, carry it across
        if not best.get("emails"):
            donor = next((m for m in members if m.get("emails")), None)
            if donor:
                for f in ("emails", "phones", "contact_method", "directness",
                          "contact_handle", "li_profiles", "contact_names"):
                    best[f] = donor.get(f, best.get(f))
        collapsed += len(members) - 1
        unique.append(best)
    return unique, collapsed


def main():
    master = store.load_master()
    hist = store.load_history()

    # pull back anything typed into the previous workbook before overwriting it
    saved = user_columns.harvest(OUT)
    restored = user_columns.restore(master, saved)
    if restored:
        store.save_master(master)
        print(f"  preserved your entries on {restored} row(s)")

    raw = list(master.values())

    # every job gets a country so it can be filed under a location sheet
    for j in raw:
        relevance.enrich(j)
        roles.enrich(j)
        experience.enrich(j)
        j["country"] = geo.country_of(
            j.get("location", ""), j.get("search_region", ""), j.get("company", "")
        )

    # one definition of "relevant", shared with daily_excel - honours the
    # include_adjacent / include_tool_users flags in profile.json
    kept = [j for j in raw if relevance.is_relevant(j)]
    noise = [j for j in raw if not relevance.is_relevant(j)]
    jobs, collapsed = collapse_duplicates(kept)

    def key(j):
        return (
            0 if j.get("status") == "Open" else 1,
            -j.get("directness", 0),
            0 if j.get("is_new") else 1,
            -(j.get("min_years") or 0),
        )

    direct = sorted([j for j in jobs if j.get("directness", 0) >= P.direct_reach_score], key=key)
    three = sorted([j for j in jobs if (j.get("min_years") is None or j["min_years"] >= P.min_years)], key=key)
    allj = sorted(jobs, key=key)
    new_leads = sorted([j for j in jobs if j.get("is_new") and j.get("directness", 0) >= P.direct_reach_score], key=key)

    wb = Workbook()
    ws = wb.active
    ws.title = "Direct HR Contact"
    write_rows(ws, direct, "direct")
    write_rows(wb.create_sheet("New Leads"), new_leads, "newleads")
    write_rows(wb.create_sheet(geo.safe_sheet_name(f"{P.name} {P.min_years}+ yrs", set())), three, "three")
    write_rows(wb.create_sheet("All Jobs"), allj, "all")

    # ---- one sheet per role family
    by_role = {}
    for j in jobs:
        by_role.setdefault(j.get("role_type") or P.role_fallback, []).append(j)
    used_names = {n.lower() for n in wb.sheetnames}
    roles_made = 0
    for rname, rows in sorted(by_role.items(), key=lambda kv: -len(kv[1])):
        if len(rows) < MIN_ROLE_ROWS:
            continue
        short = rname.split(" / ")[0]
        name = geo.safe_sheet_name(f"{short} ({len(rows)})", used_names)
        write_rows(wb.create_sheet(name), sorted(rows, key=key), f"r{roles_made}")
        roles_made += 1

    # ---- one sheet per country, biggest market first
    by_country = {}
    for j in jobs:
        by_country.setdefault(j.get("country") or "Other / Unknown", []).append(j)

    ranked = sorted(by_country.items(), key=lambda kv: -len(kv[1]))
    small, made = [], 0
    for country, rows in ranked:
        if len(rows) < MIN_COUNTRY_ROWS or country == "Other / Unknown":
            small.extend(rows)
            continue
        name = geo.safe_sheet_name(f"{country}", used_names)
        write_rows(wb.create_sheet(name), sorted(rows, key=key), f"c{made}")
        made += 1
    if small:
        name = geo.safe_sheet_name("Other Countries", used_names)
        write_rows(wb.create_sheet(name), sorted(small, key=key), "csmall")

    if noise:
        write_rows(wb.create_sheet("Filtered Out"), sorted(noise, key=key)[:800], "noise")
    history_sheet(wb.create_sheet("Run History"), hist)
    summary_sheet(wb.create_sheet("Summary"), jobs, hist, by_country, collapsed, by_role, len(noise))

    wb.save(OUT)
    print(f"Saved {OUT}")
    print(f"  unique {len(jobs)} | dropped {len(noise)} unrelated | collapsed {collapsed} duplicates | raw {len(raw)}")
    print(f"  new-leads {len(new_leads)} | direct-reach {len(direct)} | {P.min_years}+yrs {len(three)}")
    print(f"  role sheets: {roles_made} | country sheets: {made} (+{len(small)} in Other Countries)")


if __name__ == "__main__":
    main()
