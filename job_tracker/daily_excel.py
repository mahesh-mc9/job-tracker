"""
Build the small daily workbook that gets sent to Telegram.

The master workbook stays on the laptop and keeps growing. This one is a
snapshot of what is actionable right now: what is new since the last run, and
every open lead you can still contact. Duplicates are already collapsed
upstream, and each sheet is de-duplicated again by Job ID before writing.
"""

import os
from html import escape
from datetime import datetime

from openpyxl import Workbook

from . import build_excel
from . import experience
from . import geo
from . import relevance
from . import roles
from . import store

from .settings import P

HERE = P.data_dir


def out_path(run_at=None):
    dt = run_at or datetime.now()
    slot = "AM" if dt.hour < 13 else "PM"
    return os.path.join(HERE, f"{P.daily_prefix}_{dt:%Y-%m-%d}_{slot}.xlsx")


def _dedupe(rows):
    """Belt and braces: never let the same Job ID appear twice on a sheet."""
    seen, out = set(), []
    for j in rows:
        jid = j.get("job_id")
        if jid in seen:
            continue
        seen.add(jid)
        out.append(j)
    return out


def build(master=None, run_at=None):
    master = master if master is not None else store.load_master()
    raw = list(master.values())

    for j in raw:
        relevance.enrich(j)
        roles.enrich(j)
        experience.enrich(j)
        j.setdefault("country", geo.country_of(
            j.get("location", ""), j.get("search_region", ""), j.get("company", "")))

    raw = [j for j in raw if relevance.is_relevant(j)]
    jobs, collapsed = build_excel.collapse_duplicates(raw)

    def key(j):
        return (
            0 if j.get("status") == "Open" else 1,
            -j.get("directness", 0),
            -(j.get("min_years") or 0),
        )

    open_jobs = [j for j in jobs if j.get("status") == "Open"]
    new_all = _dedupe(sorted([j for j in open_jobs if j.get("is_new")], key=key))
    new_direct = _dedupe([j for j in new_all if j.get("directness", 0) >= P.direct_reach_score])
    todo = _dedupe(sorted(
        [j for j in open_jobs if j.get("directness", 0) >= P.direct_reach_score and not j.get("applied")],
        key=key))
    three_new = _dedupe([j for j in new_all
                         if j.get("min_years") is None or j["min_years"] >= P.min_years])

    wb = Workbook()
    ws = wb.active
    ws.title = "New Leads (contactable)"
    build_excel.write_rows(ws, new_direct, "dnewdirect")
    build_excel.write_rows(wb.create_sheet("New Today"), three_new, "dnew")
    build_excel.write_rows(wb.create_sheet("All Open Leads"), todo, "dtodo")

    # role split of everything new
    by_role = {}
    for j in new_all:
        by_role.setdefault(j.get("role_type") or P.role_fallback, []).append(j)
    used = {n.lower() for n in wb.sheetnames}
    for rname, rows in sorted(by_role.items(), key=lambda kv: -len(kv[1])):
        if len(rows) < P.min_role_rows:
            continue
        name = geo.safe_sheet_name(f"{rname.split(' / ')[0]} ({len(rows)})", used)
        build_excel.write_rows(wb.create_sheet(name), _dedupe(sorted(rows, key=key)), f"dr{len(used)}")

    # country split of everything new
    by_country = {}
    for j in new_all:
        by_country.setdefault(j.get("country") or "Other / Unknown", []).append(j)
    for country, rows in sorted(by_country.items(), key=lambda kv: -len(kv[1])):
        if len(rows) < P.min_country_rows:
            continue
        name = geo.safe_sheet_name(country, used)
        build_excel.write_rows(wb.create_sheet(name), _dedupe(sorted(rows, key=key)), f"d{len(used)}")

    path = out_path(run_at)
    wb.save(path)
    stats = {
        "path": path,
        "new_direct": len(new_direct),
        "new_total": len(new_all),
        "open_leads": len(todo),
        "collapsed": collapsed,
        "countries": len(by_country),
        "roles": {r: len(v) for r, v in sorted(by_role.items(), key=lambda kv: -len(kv[1]))},
    }
    return stats


def caption(stats, run_stats, master):
    jobs = list(master.values())
    open_direct = sum(1 for j in jobs
                      if j.get("status") == "Open" and j.get("directness", 0) >= P.direct_reach_score)
    emails = sum(1 for j in jobs if j.get("emails"))
    when = run_stats.get("run_at", str(datetime.now()))
    lines = [
        f"<b>{escape(P.name)} jobs — {when}</b>",
        "",
        f"🆕 <b>{stats['new_direct']}</b> new leads you can contact directly",
        f"📋 {stats['new_total']} new postings this run",
        f"📨 {stats['open_leads']} open leads not yet applied to",
        f"🌍 {stats['countries']} countries",
    ]
    if stats.get("roles"):
        lines.append("")
        lines.append("<b>New by role</b>")
        for rname, n in list(stats["roles"].items())[:8]:
            lines.append(f"  • {escape(rname)}: {n}")
    lines += [
        "",
        f"Tracked overall: {run_stats.get('total_tracked', len(jobs))} roles, "
        f"{open_direct} contactable, {emails} with an email.",
    ]
    if run_stats.get("partial_run"):
        lines.append("\n⚠️ Partial run — fewer results than usual.")
    return "\n".join(lines)


if __name__ == "__main__":
    s = build()
    print(f"Saved {s['path']}")
    for k, v in s.items():
        if k != "path":
            print(f"  {k}: {v}")
