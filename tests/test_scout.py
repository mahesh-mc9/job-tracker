import io
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from openpyxl import load_workbook

from scout import feeds
from scout.workspace import Workspace, export
from scout_app import server


class ScoutTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.space = Workspace(self.path)

    def test_feeds_filter_and_keep_source(self):
        data = [{"id": 1, "jobTitle": "Developer", "companyName": "Example",
                 "jobGeo": "Canada", "url": "https://jobicy.com/jobs/1",
                 "jobDescription": "<p>Python · USD 95,000</p>"}]
        with patch("scout.feeds.recent", return_value=data):
            job, = feeds.search("Jobicy", ["python"], ["remote"])
            self.assertEqual(job["source"], "Jobicy")
            self.assertEqual(job["pay"], 95000)
            self.assertFalse(feeds.search("Jobicy", ["developer"], ["London"]))
        self.assertEqual(feeds.salary("€82k per year"), (82000, "EUR"))
        self.assertEqual(feeds.salary("$30/hour"), (0, ""))
        self.assertIsNone(feeds.make("bad", "1", "job", "company", "", "javascript:bad"))

    def test_refresh_preserves_edits_and_private_notes(self):
        item = feeds.make("Jobicy", "42", "Engineer", "Example", "Europe", "https://example.org")
        with patch("scout.feeds.search", side_effect=lambda *args: [item.copy()]):
            self.space.collect(["Jobicy"], ["engineer"], [])
            self.space.edit(dict(item, stage="Interview", notes="=1+2", pay=120000, currency="USD"))
            self.space.collect(["Jobicy"], ["engineer"], [])
        job, = Workspace(self.path).public()["jobs"]
        self.assertEqual(job["stage"], "Interview")
        self.assertEqual(job["pay"], 120000)
        self.assertTrue(job["applied"])
        book = load_workbook(io.BytesIO(export([job])))
        self.assertEqual(book.active["K2"].data_type, "s")
        self.assertEqual(book.active["K2"].value, "=1+2")

    def test_telegram_private_and_new_only(self):
        with patch("scout.workspace.telegram_send._get",
                   return_value={"ok": True, "result": {"id": 1}}):
            self.space.telegram({"token": "1:fake", "chat": "1"})
        self.assertNotIn("fake", json.dumps(self.space.public()))
        job = feeds.make("Jobicy", 12, "Writer", "Co", "Paris", "https://example.org")
        with patch("scout.feeds.search", return_value=[job]), \
                patch("scout.workspace.telegram_send.send_document", return_value=(True, "")) as send:
            for _ in range(2):
                self.space.collect(["Jobicy"], ["writer"], [])
        send.assert_called_once()

    def test_api_requires_launch_key(self):
        http = server(self.path, 0)
        self.addCleanup(http.server_close)
        threading.Thread(target=http.serve_forever, daemon=True).start()
        self.addCleanup(http.shutdown)
        url = f"http://127.0.0.1:{http.server_port}/state"
        with self.assertRaises(HTTPError) as error:
            urlopen(url, data=b"{}")
        self.assertEqual(error.exception.code, 403)
        with urlopen(Request(url, data=b"{}", headers={"X-Scout": http.key})) as response:
            self.assertEqual(json.load(response)["jobs"], [])

    def test_schedule_and_invalid_input(self):
        with self.assertRaises(ValueError):
            self.space.start(dict(roles="", places="", hours=0, sources=["Jobicy"]))
        self.space.data.update(hours=6, last="2001-01-01T00:00:00")
        with patch.object(self.space, "start") as start:
            self.space.schedule()
            start.assert_called_once()
