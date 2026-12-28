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
    for index, job in enumerate(rows, 2):
        ws.append([job["title"], job["company"], job["location"], job["stage"],
                   job.get("applied", ""), job["source"], "Yes" if job["remote"] else "",
                   job["pay"] or "", job["currency"], job["url"], job.get("notes", ""), job["seen"]])
        for col in range(1, len(columns) + 1):
            cell = ws.cell(index, col)
            if isinstance(cell.value, str):
                cell.data_type = "s"
        if job["url"].startswith("https://"):
            ws.cell(index, 10).hyperlink = job["url"]
            ws.cell(index, 10).style = "Hyperlink"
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
        self.stop = threading.Event()
        self.progress = ""
        self.data = dict(jobs={}, roles="", places="", sources=["Jobicy", "Arbeitnow"],
                         hours=0, last="", report="")
        if self.path.exists():
            self.data.update(json.loads(self.path.read_text(encoding="utf8")))
            if self.data["report"] == "Searching…":
                self.data["report"] = "Search interrupted. Start a new search to refresh."
        # Keep the bot token out of portable workspace backups, including after upgrades.
        self.credentials = self.home / "telegram.local.json"
        legacy = self.data.pop("telegram", {})
        self.telegram_config = {}
        if self.credentials.exists():
            self.telegram_config = json.loads(self.credentials.read_text(encoding="utf8"))
        elif legacy:
            self.write_private(self.credentials, legacy)
            self.telegram_config = legacy
        if legacy:
            self.save()

    def save(self):
        self.write_private(self.path, self.data)

    def write_private(self, path, data):
        temp = tempfile.NamedTemporaryFile(dir=self.home, mode="w", encoding="utf8", delete=False)
        try:
            with temp:
                json.dump(data, temp, ensure_ascii=False)
            os.replace(temp.name, path)
        finally:
            Path(temp.name).unlink(missing_ok=True)

    def disconnect(self):
        with self.lock:
            self.credentials.unlink(missing_ok=True)
            self.telegram_config = {}

    def public(self):
        with self.lock:
            out = {k: v for k, v in self.data.items() if k not in ("jobs", "telegram")}
            return dict(out, progress=self.progress, busy=self.busy, jobs=list(self.data["jobs"].values()),
                        alerts=bool(self.telegram_config))

    def start(self, args):
        plan = self.data.get("plan")
        if plan:
            roles, places = plan["keywords"], plan["deep_locations"] + plan["wide_locations"]
        else:
            roles, places = terms(args["roles"]), terms(args["places"])
        sources = list(dict.fromkeys(args["sources"]))
        if not roles:
            raise ValueError("Enter at least one role or keyword.")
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
            self.stop.clear()
            self.busy = True
            threading.Thread(target=self.collect, args=(sources, roles, places), daemon=True).start()

    def collect(self, sources, roles, places):
        result, messages = {}, []
        try:
            from .profiles import groups
            plan = self.data.get("plan")
            tiers = groups(plan) if plan else [(roles, places)]
            total = sum(len(keys) * max(1, len(locations)) for keys, locations in tiers)
            done = 0

            def step():
                nonlocal done
                if self.stop.is_set():
                    return False
                done += 1
                self.progress = f"LinkedIn · search {done} of {total}"
                return True

            for source in sources:
                if self.stop.is_set():
                    break
                before = len(result)
                try:
                    for keys, locations in tiers:
                        if self.stop.is_set():
                            break
                        if source == "LinkedIn":
                            jobs = feeds.linkedin(keys, locations, step)
                        else:
                            self.progress = source
                            jobs = feeds.search(source, keys, locations)
                        for job in jobs:
                            result[job["id"]] = job
                    messages.append(f"{source} · {len(result)-before}")
                except Exception as err:
                    reason = getattr(err, "reason", err)
                    messages.append(f"{source} incomplete ({type(reason).__name__})")
            if self.stop.is_set():
                messages.append("Stopped. Partial results saved, alerts skipped.")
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
                cfg = self.telegram_config
                self.save()
            if new and cfg and cfg is self.telegram_config and not self.stop.is_set():
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "MC_Scout_New.xlsx"
                    path.write_bytes(export(new))
                    ok, _ = telegram_send.send_document(str(path), f"MC Scout · {len(new)} new jobs", cfg=cfg)
                    messages.append("Telegram sent" if ok else "Telegram delivery failed. Check bot permissions in Settings. Jobs saved locally.")
        except Exception:
            messages.append("Update incomplete. Check storage and connection.")
        finally:
            with self.lock:
                self.progress = ""
                self.data["report"] = "   /   ".join(messages)
                try:
                    self.save()
                except OSError:
                    self.data["report"] = "Storage error. Check disk space and permissions before restarting."
                finally:
                    self.busy = False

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
        destination = str(args.get("chat", "")).strip()
        if not re.fullmatch(r"-?[0-9]+", destination):
            raise ValueError("Choose a chat or enter its numeric chat ID.")
        chat = telegram_send._get(token, "getChat", {"chat_id": destination})
        if not chat.get("ok"):
            raise ValueError("Telegram could not verify the chat.")
        info = chat["result"]
        if args.get("preview"):
            return {"destination": info.get("title") or info.get("first_name") or "Chat",
                    "type": info.get("type", "chat"), "id": str(info["id"])}
        with self.lock:
            cfg = dict(bot_token=token, chat_id=chat["result"]["id"], enabled=True)
            self.write_private(self.credentials, cfg)
            self.telegram_config = cfg
        return {"ok": True}
