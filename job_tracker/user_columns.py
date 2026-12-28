"""
Preserve everything you type into the workbook.

The sheet is rewritten on every run, so anything you enter by hand would be
destroyed. Before each rebuild we harvest your columns out of the existing
file, keyed by Job ID, and fold them back into master_jobs.json - so your notes
live in the database, not just the spreadsheet, and survive even if the .xlsx
is deleted.
"""

import os

from openpyxl import load_workbook

# columns you own; the scraper never writes these
USER_FIELDS = ["applied", "applied_on", "response", "notes"]
USER_HEADERS = {
    "Applied": "applied",
    "Applied On": "applied_on",
    "Response": "response",
    "Notes": "notes",
}


def harvest(xlsx_path):
    """Read user-entered cells out of an existing workbook -> {job_id: {...}}."""
    if not os.path.exists(xlsx_path):
        return {}

    found = {}
    try:
        wb = load_workbook(xlsx_path, data_only=True)
    except Exception:
        return {}

    for ws in wb.worksheets:
        headers = {}
        for c in range(1, ws.max_column + 1):
            v = ws.cell(row=1, column=c).value
            if v:
                headers[str(v).strip()] = c
        if "Job ID" not in headers:
            continue
        idc = headers["Job ID"]
        cols = {f: headers[h] for h, f in USER_HEADERS.items() if h in headers}
        if not cols:
            continue

        for r in range(2, ws.max_row + 1):
            jid = ws.cell(row=r, column=idc).value
            if not jid:
                continue
            jid = str(jid).strip()
            vals = {}
            for field, c in cols.items():
                v = ws.cell(row=r, column=c).value
                if v not in (None, "", "-"):
                    vals[field] = v if not hasattr(v, "strftime") else v.strftime("%Y-%m-%d")
            if vals:
                # a job appears on several sheets; keep the richest version
                if jid not in found or len(vals) > len(found[jid]):
                    found[jid] = vals
    return found


def restore(master, harvested):
    """Fold harvested notes back into the master store. Returns count restored."""
    n = 0
    for jid, vals in harvested.items():
        if jid in master:
            for k, v in vals.items():
                master[jid][k] = v
            n += 1
    return n
