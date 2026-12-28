"""Private dashboard workspace. The legacy CLI's profiles and workbooks stay separate."""
import io
import json
import os
import re
import tempfile
import threading
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from job_tracker import telegram_send
from . import feeds

STAGES = ("New", "Saved", "Applied", "Interview", "Offer", "Closed")


def stamp():
    return datetime.now().isoformat(timespec="seconds")


def export(rows):
    wb = Workbook()
    ws = wb.active
    ws.title = "MC Scout"
    columns = ("Role", "Company", "Location", "Stage", "Applied", "Source", "Remote",
               "Annual pay estimate", "Currency", "Link", "Notes", "First seen")
    ws.append(columns)
    for job in rows:
        ws.append([job["title"], job["company"], job["location"], job["stage"],
                   job.get("applied", ""), job["source"], "Yes" if job["remote"] else "",
                   job["pay"] or "", job["currency"], job["url"], job.get("notes", ""), job["seen"]])
        for cell in ws[ws.max_row]:
            if isinstance(cell.value, str):
                cell.data_type = "s"
        if job["url"].startswith("https://"):
            ws.cell(ws.max_row, 10).hyperlink = job["url"]
            ws.cell(ws.max_row, 10).style = "Hyperlink"
    for i, cell in enumerate(ws[1], 1):
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="153847")
        ws.column_dimensions[get_column_letter(i)].width = (38,25,22,16,16,18,12,24,12,45,40,22)[i-1]
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    stream = io.BytesIO()
    wb.save(stream)
    return stream.getvalue()


def terms(value):
    return list(dict.fromkeys(s.strip() for s in value.split(",") if s.strip()))


class Workspace:
    def __init__(self, home):
        self.home = Path(home)
        self.home.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.path = self.home / "workspace.json"
        self.lock = threading.RLock()
        self.busy = False
        self.data = dict(jobs={}, roles="", places="", sources=["Jobicy", "Arbeitnow"],
                         hours=0, last="", report="", telegram={})
        if self.path.exists():
            self.data.update(json.loads(self.path.read_text(encoding="utf8")))

    def save(self):
        with tempfile.NamedTemporaryFile(dir=self.home, mode="w", encoding="utf8", delete=False) as f:
            json.dump(self.data, f, ensure_ascii=False)
        os.replace(f.name, self.path)

    def public(self):
        with self.lock:
            out = {k: v for k, v in self.data.items() if k not in ("jobs", "telegram")}
            return dict(out, busy=self.busy, jobs=list(self.data["jobs"].values()),
                        alerts=bool(self.data["telegram"]))

    def start(self, args):
        roles, places = terms(args["roles"]), terms(args["places"])
        sources = list(dict.fromkeys(args["sources"]))
        if not 1 <= len(roles) <= 5 or len(places) > 5 or any(len(t)>100 for t in roles+places):
            raise ValueError("Enter one to five roles and up to five locations.")
        if not sources or not set(sources).issubset(feeds.SOURCES):
            raise ValueError("Choose at least one job source.")
        if args["hours"] not in (0, 6, 12, 24):
            raise ValueError("Choose a refresh interval.")
        with self.lock:
            if self.busy:
                raise ValueError("A search is already running.")
            self.data.update(roles=", ".join(roles), places=", ".join(places), sources=sources,
                             hours=args["hours"], last=stamp(), report="Searching…")
            self.save()
            self.busy = True
            threading.Thread(target=self.collect, args=(sources, roles, places), daemon=True).start()

    def collect(self, sources, roles, places):
        result, messages = {}, []
        try:
            for source in sources:
                try:
                    jobs = feeds.search(source, roles, places)
                    result.update((j["id"], j) for j in jobs)
                    messages.append(f"{source} · {len(jobs)}")
                except Exception as err:
                    reason = getattr(err, "reason", err)
                    messages.append(f"{source} unavailable ({type(reason).__name__})")
            with self.lock:
                existing = self.data["jobs"]
                new = []
                for key, row in result.items():
                    if key not in existing:
                        row.update(seen=stamp(), stage="New", notes="")
                        new.append(row.copy())
                    if key in existing:
                        # Refresh the listing without overwriting user corrections.
                        for field in ("description", "url"):
                            existing[key][field] = row[field]
                    else:
                        existing[key] = row
                messages.insert(0, f"{len(new)} new")
                cfg = self.data["telegram"]
                self.save()
            if new and cfg:
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "MC_Scout_New.xlsx"
                    path.write_bytes(export(new))
                    ok, _ = telegram_send.send_document(str(path), f"MC Scout · {len(new)} new jobs", cfg=cfg)
                    messages.append("Telegram sent" if ok else "Telegram delivery failed")
        except Exception:
            messages.append("Update incomplete. Check storage and connection.")
        finally:
            with self.lock:
                self.busy = False
                self.data["report"] = "   /   ".join(messages)
                self.save()

    def schedule(self):
        with self.lock:
            hours = self.data["hours"]
            if hours and not self.busy and (datetime.now() - datetime.fromisoformat(
                    self.data["last"])).total_seconds() >= hours * 3600:
                self.start(self.data)

    def edit(self, args):
        with self.lock:
            jobs = self.data["jobs"]
            key = args.get("id")
            if not key:
                url = args.get("url", "").strip()
                if url and not re.match(r"^https://[^\s/]+", url):
                    raise ValueError("Use an https:// address or leave the link empty.")
                key = "Manual:" + uuid4().hex
                row = dict(id=key, source="Manual", seen=stamp(), url=url, description="")
            else:
                row = jobs[key].copy()
            if args["stage"] not in STAGES:
                raise ValueError("Unknown stage.")
            for field in ("title", "company", "location", "notes"):
                row[field] = args[field].strip()[:5000]
            if not row["title"] or not row["company"]:
                raise ValueError("Enter a role and company.")
            row.update(stage=args["stage"], pay=max(0, int(args["pay"] or 0)),
                       currency=args["currency"][:6], remote=bool(args["remote"]))
            if row["stage"] in ("Applied", "Interview", "Offer") and not row.get("applied"):
                row["applied"] = stamp()[:10]
            jobs[key] = row
            self.save()

    def telegram(self, args):
        token = args["token"].strip()
        if not re.fullmatch(r"\d+:[A-Za-z0-9_-]+", token):
            raise ValueError("Check the bot token from BotFather.")
        if args.get("discover"):
            response = telegram_send._get(token, "getUpdates")
            chats = {}
            for update in response.get("result", []):
                chat = update.get("message", {}).get("chat", {})
                if chat:
                    chats[str(chat["id"])] = chat.get("title") or chat.get("first_name", "Chat")
            if not chats:
                raise ValueError("No recent chats. Send /start to the bot, check the token and retry.")
            return {"chats": chats}
        chat = telegram_send._get(token, "getChat", {"chat_id": args["chat"]})
        if not chat.get("ok"):
            raise ValueError("Telegram could not verify the chat.")
        with self.lock:
            self.data["telegram"] = dict(bot_token=token, chat_id=chat["result"]["id"], enabled=True)
            self.save()
        return {"ok": True}
