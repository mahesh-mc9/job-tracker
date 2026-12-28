"""Exercise Telegram multipart delivery with an in-memory transport, never a real bot."""
import io
import json
import tempfile
import unittest
from email.parser import BytesParser
from email.policy import default
from pathlib import Path
from unittest.mock import patch

from openpyxl import load_workbook

from scout.feeds import make
from scout.workspace import Workspace


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.space = Workspace(self.home)
        self.token = "123:fictional"
        self.destination = {"id": -123, "type": "group", "title": "Sample room"}
        self.requests = []
        self.accept = True
        transport = patch("job_tracker.telegram_send.urllib.request.urlopen", self.respond)
        transport.start()
        self.addCleanup(transport.stop)

    def respond(self, request, **kwargs):
        if isinstance(request, str):
            if "getUpdates" in request:
                result = [{"message": {"chat": self.destination}}]
            else:
                self.assertIn("getChat?chat_id=-123", request)
                result = self.destination
            return io.BytesIO(json.dumps({"ok": True, "result": result}).encode())
        self.assertTrue(request.full_url.endswith("/sendDocument"))
        headers = f"Content-Type: {request.get_header('Content-type')}\r\n\r\n".encode()
        message = BytesParser(policy=default).parsebytes(headers + request.data)
        self.requests.append({part.get_param("name", header="content-disposition"):
                              part.get_payload(decode=True) for part in message.iter_parts()})
        return io.BytesIO(json.dumps({"ok": self.accept}).encode())

    def connect(self):
        args = {"token": self.token, "chat": "-123"}
        self.assertEqual(self.space.telegram(dict(args, discover=True))["chats"]["-123"], "Sample room")
        self.assertEqual(self.space.telegram(dict(args, preview=True))["destination"], "Sample room")
        self.assertFalse(self.space.public()["alerts"])
        self.space.telegram(args)
        self.assertEqual(self.requests, [])

    def collect(self, uid):
        row = make("Jobicy", uid, "Engineer", "Fictional", "Remote", "https://example.org")
        with patch("scout.feeds.search", return_value=[row]):
            self.space.collect(["Jobicy"], ["Engineer"], [])

    def test_simulated_delivery_and_disconnect(self):
        self.collect(1)
        job = self.space.public()["jobs"][0]
        self.space.edit(dict(job, notes="Private note", stage="Applied"))
        self.connect()
        self.space = Workspace(self.home)
        self.collect(2)
        self.collect(2)
        payload, = self.requests
        self.assertEqual(payload["chat_id"], b"-123")
        self.assertIn(b"1 new", payload["caption"])
        sheet = load_workbook(io.BytesIO(payload["document"])).active
        self.assertEqual(sheet.max_row, 2)
        self.assertEqual(sheet["A2"].value, "Engineer")
        self.assertIsNone(sheet["K2"].value)
        self.assertNotIn(self.token, self.space.path.read_text())
        self.space.disconnect()
        self.collect(3)
        self.assertEqual(len(self.requests), 1)
        self.assertFalse(Workspace(self.home).public()["alerts"])

    def test_rejected_delivery_keeps_job(self):
        self.connect()
        self.accept = False
        self.collect(3)
        self.assertIn("delivery failed", self.space.public()["report"])
        self.assertEqual(len(Workspace(self.home).public()["jobs"]), 1)

    def test_upgrade_moves_token_and_recovers_interrupted_status(self):
        cfg = dict(bot_token=self.token, chat_id=-123, enabled=True)
        self.space.path.write_text(json.dumps({"telegram": cfg, "report": "Searching…"}), encoding="utf8")
        upgraded = Workspace(self.home)
        self.assertTrue(upgraded.public()["alerts"])
        self.assertNotIn(self.token, upgraded.path.read_text(encoding="utf8"))
        self.assertIn("interrupted", upgraded.public()["report"])
        self.assertEqual(json.loads(upgraded.credentials.read_text()), cfg)

    def test_invalid_destination(self):
        with self.assertRaises(ValueError):
            self.space.telegram({"token": self.token, "chat": "wrong"})
        self.assertFalse(self.space.public()["alerts"])
