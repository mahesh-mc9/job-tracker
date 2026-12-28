"""
Telegram delivery for the daily workbook.

Credentials live in telegram_config.json (never inline, never committed).
Run directly to check the bot and chat are reachable:

    python -m job_tracker.telegram_send --check
"""

import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(HERE, "telegram_config.json")
DISABLED = "Telegram disabled or not configured"
API = "https://api.telegram.org/bot{token}/{method}"
MAX_BYTES = 50 * 1024 * 1024   # Telegram bot upload ceiling


def load_config(require_chat=True):
    if not os.path.exists(CONFIG):
        return None
    with open(CONFIG, encoding="utf-8-sig") as f:
        cfg = json.load(f)
    if not cfg.get("bot_token") or (require_chat and not cfg.get("chat_id")):
        return None
    return cfg


def _get(token, method, params=None, timeout=30):
    """Plain GET for everything that isn't a file upload."""
    url = API.format(token=token, method=method)
    if params:
        url += "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"ok": False, "description": f"HTTP {e.code}: {raw[:200]}"}
    except Exception as e:
        return {"ok": False, "description": f"{type(e).__name__}: {e}"}


def _post(token, method, fields, files=None, timeout=180):
    """Multipart POST; Telegram needs multipart for document uploads."""
    if not files:
        return _get(token, method, fields, timeout)
    boundary = uuid.uuid4().hex
    body = bytearray()
    for k, v in fields.items():
        body += f"--{boundary}\r\n".encode()
        body += f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode()
        body += f"{v}\r\n".encode()
    for k, path in (files or {}).items():
        name = os.path.basename(path)
        ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
        with open(path, "rb") as f:
            data = f.read()
        body += f"--{boundary}\r\n".encode()
        body += (f'Content-Disposition: form-data; name="{k}"; '
                 f'filename="{name}"\r\n').encode()
        body += f"Content-Type: {ctype}\r\n\r\n".encode()
        body += data + b"\r\n"
    body += f"--{boundary}--\r\n".encode()

    req = urllib.request.Request(
        API.format(token=token, method=method),
        data=bytes(body),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"ok": False, "description": f"HTTP {e.code}: {raw[:200]}"}
    except Exception as e:
        return {"ok": False, "description": f"{type(e).__name__}: {e}"}


def check():
    """Verify the bot and the chat without posting anything to the group."""
    cfg = load_config()
    if not cfg:
        return False, ("telegram_config.json missing or incomplete - copy "
                       "telegram_config.example.json to telegram_config.json "
                       "and fill in your bot token and chat id")
    me = _post(cfg["bot_token"], "getMe", {}, timeout=30)
    if not me.get("ok"):
        return False, f"getMe failed: {me.get('description')}"
    bot = me["result"].get("username")
    chat = _post(cfg["bot_token"], "getChat", {"chat_id": cfg["chat_id"]}, timeout=30)
    if not chat.get("ok"):
        return False, f"bot @{bot} is valid, but getChat failed: {chat.get('description')}"
    c = chat["result"]
    return True, f"bot @{bot} -> chat '{c.get('title') or c.get('id')}' ({c.get('type')})"


def send_document(path, caption="", *, cfg=None):
    if cfg is None:
        cfg = load_config()
    if not cfg or cfg.get("enabled") is not True:
        return False, DISABLED
    if not os.path.exists(path):
        return False, f"file not found: {path}"
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        return False, f"file is {size/1e6:.1f} MB, over Telegram's 50 MB limit"

    r = _post(
        cfg["bot_token"], "sendDocument",
        {"chat_id": cfg["chat_id"], "caption": caption[:1024],
         "parse_mode": "HTML", "disable_notification": "false"},
        {"document": path},
    )
    if r.get("ok"):
        return True, f"sent {os.path.basename(path)} ({size/1024:.0f} KB)"
    return False, str(r.get("description"))[:200]


def send_message(text):
    cfg = load_config()
    if not cfg or cfg.get("enabled") is not True:
        return False, DISABLED
    r = _post(cfg["bot_token"], "sendMessage",
              {"chat_id": cfg["chat_id"], "text": text[:4096],
               "parse_mode": "HTML", "disable_web_page_preview": "true"}, timeout=30)
    return bool(r.get("ok")), str(r.get("description", "sent"))[:200]


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Inspect Telegram without sending messages.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="Verify the bot and destination")
    group.add_argument("--chats", action="store_true", help="List recent chat IDs")
    if parser.parse_args().chats:
        cfg = load_config(require_chat=False)
        if not cfg:
            sys.exit("Set bot_token in telegram_config.json first.")
        response = _get(cfg["bot_token"], "getUpdates")
        if not response.get("ok"):
            sys.exit(response.get("description", "Could not retrieve updates"))
        chats = {}
        for update in response["result"]:
            chat = update.get("message", {}).get("chat")
            if chat:
                chats[chat["id"]] = chat.get("title") or chat.get("first_name", "")
        if not chats:
            sys.exit("No recent messages. Send /start to your bot and retry.")
        for chat_id, name in chats.items():
            print(chat_id, name)
        sys.exit(0)
    ok, msg = check()
    print(("OK   " if ok else "FAIL ") + msg)
    sys.exit(0 if ok else 1)
