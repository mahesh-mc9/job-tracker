"""
Loads profile.json - the one place anything domain-specific is defined.

The Python modules contain no product names, no keyword lists and no role
rules. They read everything from here, so tracking a different skill means
editing one JSON file, never the code.

    from .settings import P
    P.keywords            -> list[str]
    P.core_re             -> compiled regex
    P.role_rules          -> [(label, [title patterns], [desc patterns]), ...]

Point at a different file with the JOB_PROFILE environment variable:

    set JOB_PROFILE=profiles/sap-abap.json
"""

import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FILE = os.path.join(HERE, "profile.json")


LOCAL_FILE = os.path.join(HERE, "profile.local.json")


def strings(value, key):
    if not isinstance(value, list) or any(not isinstance(v, str) or not v.strip() for v in value):
        raise ValueError(f"{key} must be a list of nonblank strings")
    return [v.strip() for v in value]


class Profile:
    def __init__(self, path=None):
        self.path = path or os.environ.get("JOB_PROFILE") or (LOCAL_FILE if os.path.isfile(LOCAL_FILE) else DEFAULT_FILE)
        if not os.path.isabs(self.path):
            self.path = os.path.join(HERE, self.path)
        if not os.path.exists(self.path):
            raise FileNotFoundError(
                f"Profile not found: {self.path}\n"
                "Copy profiles/_template.json to profile.json and fill it in.")
        with open(self.path, encoding="utf-8-sig") as f:
            self.raw = json.load(f)

        s = self.raw.get("search", {})
        rel = self.raw.get("relevance", {})
        out = self.raw.get("output", {})
        flt = self.raw.get("filters", {})
        hk = self.raw.get("housekeeping", {})

        self.name = self.raw.get("name", "Jobs")

        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Give your profile a name")
        slug = re.sub(r"[^\w-]+", "_", self.name).strip("_")
        if not slug:
            raise ValueError("Profile name must include letters or numbers")
        self.data_dir = os.path.join(HERE, "data", "jobs-" + slug)
        if out.get("legacy_root") is True:
            self.data_dir = HERE

        # ---- output
        self.master_workbook = out.get("master_workbook", f"{slug}_MASTER.xlsx")
        self.daily_prefix = out.get("daily_prefix", f"{slug}_Daily")

        for filename in (self.master_workbook, self.daily_prefix):
            if not filename or re.search(r'[<>:"/\\|?*]', filename):
                raise ValueError("Use plain filenames in output settings")
        if not self.master_workbook.endswith(".xlsx"):
            raise ValueError("master_workbook must end in .xlsx")

        # ---- search
        self.keywords = s.get("keywords", [self.name])
        self.keywords_lite = s.get("keywords_lite", self.keywords[:3])
        self.deep_locations = s.get("deep_locations", [])
        self.wide_locations = s.get("wide_locations", [])
        self.keywords = strings(self.keywords, "keywords")
        self.keywords_lite = strings(self.keywords_lite, "keywords_lite")
        self.deep_locations = strings(self.deep_locations, "deep_locations")
        self.wide_locations = strings(self.wide_locations, "wide_locations")
        if not self.keywords or not (self.deep_locations or self.wide_locations):
            raise ValueError("Set search.keywords and at least one deep or wide location")
        if self.wide_locations and not self.keywords_lite:
            raise ValueError("Wide locations need keywords_lite")
        self.max_pages = int(s.get("max_pages", 10))
        self.max_pages_wide = int(s.get("max_pages_wide", 4))
        self.dead_pages = int(s.get("dead_pages", 2))
        self.req_delay = tuple(s.get("req_delay", [0.35, 0.8]))
        self.workers = int(s.get("workers", 12))

        if min(self.workers, self.dead_pages, self.max_pages, self.max_pages_wide) < 1:
            raise ValueError("Workers and page counts must be positive")
        if len(self.req_delay) != 2 or not 0 <= self.req_delay[0] <= self.req_delay[1]:
            raise ValueError("req_delay needs [minimum, maximum] seconds")

        # ---- relevance
        self.core_re = re.compile(rel.get("core") or "|".join(map(re.escape, self.keywords + self.keywords_lite)), re.I)
        eco = rel.get("ecosystem") or r"(?!x)x"          # never matches if unset
        ctx = rel.get("context") or r"(?!x)x"
        self.ecosystem_re = re.compile(eco, re.I)
        self.context_re = re.compile(ctx, re.I)
        v = rel.get("verdicts", {})
        self.verdict_core = v.get("core", f"Core {self.name}")
        self.verdict_jd = v.get("jd", f"{self.name} (JD)")
        self.verdict_adjacent = v.get("adjacent", "Adjacent")
        self.verdict_unrelated = v.get("unrelated", "Unrelated")
        self.verdict_tool_user = v.get("tool_user", f"Uses {self.name}")
        tu = rel.get("tool_user_titles")
        self.tool_user_re = re.compile(tu, re.I) if tu else None
        self.include_adjacent = bool(flt.get("include_adjacent", True))
        self.include_tool_users = bool(flt.get("include_tool_users", True))
        self.relevant_verdicts = [self.verdict_core, self.verdict_jd]
        if self.include_tool_users:
            self.relevant_verdicts.append(self.verdict_tool_user)
        if self.include_adjacent:
            self.relevant_verdicts.append(self.verdict_adjacent)
        self.relevant_verdicts = tuple(self.relevant_verdicts)

        # ---- roles
        self.role_rules = [
            (f.get("label", "Other"), f.get("title", []), f.get("description", []))
            for f in self.raw.get("roles", {}).get("families", [])
        ]
        self.role_fallback = self.raw.get("roles", {}).get("fallback", "Other / General")

        for label, titles, descriptions in self.role_rules:
            for pattern in strings(titles, label) + strings(descriptions, label):
                re.compile(pattern, re.I)

        # ---- skills
        self.skill_terms = self.raw.get("skills", {}).get("terms", [])

        # ---- filters
        self.min_years = int(flt.get("min_years", 0))
        self.direct_reach_score = int(flt.get("direct_reach_score", 55))
        self.min_country_rows = int(flt.get("min_country_rows", 5))
        self.min_role_rows = int(flt.get("min_role_rows", 3))

        # ---- housekeeping
        self.keep_daily_days = int(hk.get("keep_daily_days", 21))
        self.drop_text_after_days = int(hk.get("drop_text_after_days", 90))
        self.max_log_mb = int(hk.get("max_log_mb", 5))

    def __repr__(self):
        return (f"<Profile {self.name!r} "
                f"{len(self.keywords)} keywords, "
                f"{len(self.deep_locations) + len(self.wide_locations)} locations, "
                f"{len(self.role_rules)} role families>")


P = Profile()
os.makedirs(P.data_dir, exist_ok=True)

if __name__ == "__main__":
    print(P.path, P, P.data_dir, sep="\n")
