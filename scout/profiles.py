"""Import search terms only. Never interpret paths, credentials or code from profiles."""
import re
import threading
from uuid import uuid4

from .workspace import Workspace


def clean_list(value, label):
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{label} must be a list of nonempty text values.")
    return list(dict.fromkeys(x.strip() for x in value))


def normalize(profile):
    if not isinstance(profile, dict) or not isinstance(profile.get("search"), dict):
        raise ValueError("Choose a Classic search profile such as profile.local.json.")
    name = profile.get("name", "")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Give this search a name.")
    if name.strip().casefold() == "main workspace":
        raise ValueError("Choose a name other than Main workspace.")
    s = profile["search"]
    keywords = clean_list(s.get("keywords", []), "Keywords")
    lite = clean_list(s.get("keywords_lite", keywords[:3]), "Wide keywords")
    deep = clean_list(s.get("deep_locations", []), "Main locations")
    wide = clean_list(s.get("wide_locations", []), "Wide locations")
    if not keywords or not (deep or wide) or (wide and not lite):
        raise ValueError("The profile needs keywords and locations for each search group.")
    return dict(name=name.strip(), keywords=keywords, keywords_lite=lite,
                deep_locations=deep, wide_locations=wide)


def groups(profile):
    return [(profile[key], profile[places]) for key, places in (
        ("keywords", "deep_locations"), ("keywords_lite", "wide_locations"))
        if profile[places]]


class Library:
    def __init__(self, main):
        self.root = main.home / "imports"
        self.lock = threading.RLock()
        self.spaces = {"": main}
        for path in self.root.glob("*/workspace.json"):
            if re.fullmatch("[a-f0-9]{32}", path.parent.name):
                self.spaces[path.parent.name] = Workspace(path.parent)

    def all(self):
        with self.lock:
            return dict(self.spaces)

    def add(self, profile):
        plan = normalize(profile)
        with self.lock:
            for space in self.spaces.values():
                if space.data.get("plan", {}).get("name", "").casefold() == plan["name"].casefold():
                    raise ValueError("This name already exists. Choose another name or open the saved search.")
            key = uuid4().hex
            space = Workspace(self.root / key)
            space.data.update(plan=plan, roles=", ".join(plan["keywords"]),
                              places=", ".join(plan["deep_locations"] + plan["wide_locations"]))
            space.save()
            self.spaces[key] = space
            return key
