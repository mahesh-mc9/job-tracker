"""
One-off: enrich an existing raw_jobs.json with contact fields and seed the
master store, without re-hitting the network. Used to bootstrap the first run.
"""

import json
import os
from datetime import datetime

from . import build_excel
from . import contacts
from . import store

from .settings import P

HERE = P.data_dir
RAW = os.path.join(HERE, "raw_jobs.json")


def main():
    with open(RAW, encoding="utf-8") as f:
        jobs = json.load(f)

    for j in jobs:
        j.update(contacts.extract(j.get("description", ""), j.get("url", ""), j.get("company", "")))

    master, stats = store.merge(jobs, run_at=datetime.now().strftime(store.STAMP))
    build_excel.main()
    for k, v in stats.items():
        print(f"  {k:>16}: {v}")


if __name__ == "__main__":
    main()
