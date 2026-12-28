"""Profile compatibility and isolation checks using only the public example."""
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from scout.profiles import Library, groups, normalize
from scout.workspace import Workspace


class ImportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.main = Workspace(self.path)
        self.library = Library(self.main)
        self.profile = json.loads((Path(__file__).resolve().parents[1] /
                                   "profiles/teamcenter.json").read_text(encoding="utf8"))

    def wait(self, space):
        limit = time.monotonic() + 4
        while space.busy and time.monotonic() < limit:
            time.sleep(0.01)
        self.assertFalse(space.busy)

    def test_complete_search_and_isolation(self):
        self.main.data.update(roles="Original", hours=12)
        self.main.save()
        before = self.main.path.read_bytes()
        self.profile.update(output={"legacy_root": True}, telegram={"bot_token": "private"})
        key = self.library.add(self.profile)
        space = self.library.all()[key]
        self.assertNotIn("legacy_root", space.path.read_text())
        self.assertNotIn("private", space.path.read_text())
        self.assertFalse(space.public()["alerts"])
        self.assertEqual(space.data["hours"], 0)
        expected = self.profile["search"]
        expected_pairs = {(k, p) for keywords, places in [
            ("keywords", "deep_locations"), ("keywords_lite", "wide_locations")]
            for k in expected[keywords] for p in expected[places]}
        calls = []

        def fetch(url):
            query = parse_qs(urlsplit(url).query)
            calls.append((query["keywords"][0], query["location"][0]))
            return '<li data-entity-urn="urn:li:jobPosting:42"><h3 class="base-search-card__title">Teamcenter</h3></li>'

        with patch("scout.feeds.fetch", fetch), patch("scout.feeds.time.sleep"):
            space.start(dict(sources=["LinkedIn"], hours=6))
            self.wait(space)
        self.assertEqual(len(calls), 193)
        self.assertEqual(set(calls), expected_pairs)
        self.assertEqual(len(space.public()["jobs"]), 1)
        restored = Library(Workspace(self.path)).all()[key]
        self.assertEqual(restored.public()["plan"], normalize(self.profile))
        self.assertEqual(restored.public()["hours"], 6)
        self.assertEqual(self.main.path.read_bytes(), before)

    def test_direct_search_has_no_five_item_limit(self):
        s = self.profile["search"]
        with patch("scout.feeds.search", return_value=[]) as feed:
            self.main.start(dict(roles=", ".join(s["keywords"]),
                                 places=", ".join(s["deep_locations"] + s["wide_locations"]),
                                 sources=["Jobicy"], hours=0))
            self.wait(self.main)
            _, keywords, locations = feed.call_args.args
            self.assertEqual((len(keywords), len(locations)), (8, 51))

    def test_validation_and_quoted_city(self):
        self.profile["search"] = dict(keywords=["C++"], deep_locations=["Paris, France"])
        key = self.library.add(self.profile)
        self.assertEqual(groups(self.library.all()[key].data["plan"]), [(["C++"], ["Paris, France"])])
        with self.assertRaises(ValueError):
            self.library.add(self.profile)
        for data in ({}, {"name": "X", "search": {"keywords": "bad"}}, {"name": "Y", "search": {}}):
            with self.assertRaises(ValueError):
                self.library.add(data)
        self.assertEqual(len(self.library.all()), 2)

    def test_stop_keeps_partial_results_without_alerts(self):
        key = self.library.add(self.profile)
        space = self.library.all()[key]

        def stop(url):
            space.stop.set()
            return '<li data-entity-urn="urn:li:jobPosting:7"><h3 class="base-search-card__title">Test</h3></li>'

        space.telegram_config = {"enabled": True}
        with patch("scout.feeds.fetch", side_effect=stop) as fetch, \
                patch("scout.feeds.time.sleep"), patch("scout.workspace.telegram_send.send_document") as send:
            space.start(dict(sources=["LinkedIn"], hours=0))
            self.wait(space)
            fetch.assert_called_once()
            send.assert_not_called()
        self.assertIn("Stopped", space.data["report"])
        self.assertEqual(len(space.data["jobs"]), 1)
