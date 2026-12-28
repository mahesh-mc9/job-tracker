"""MC Scout browser-based desktop launcher."""
import argparse
import json
import os
import secrets
import shutil
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from scout import VERSION
from scout.profiles import Library
from scout.workspace import Workspace, export

WEB = Path(__file__).resolve().parent / "scout" / "web"
FILES = {"/": ("index.html", "text/html"), "/app.css": ("app.css", "text/css"),
         "/app.js": ("app.js", "text/javascript"), "/mark.svg": ("mark.svg", "image/svg+xml")}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, payload, mime="application/json", status=200):
        if not isinstance(payload, bytes):
            payload = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path not in FILES:
            return self.reply({}, status=404)
        name, mime = FILES[self.path]
        self.reply((WEB / name).read_bytes(), mime + "; charset=utf-8")

    def do_POST(self):
        if not secrets.compare_digest(self.headers.get("X-Scout", "").encode(), self.server.key.encode()):
            return self.reply({"error": "Reopen MC Scout from its launcher."}, status=403)
        library = self.server.library
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1048576:
                raise ValueError("Request too large.")
            args = json.loads(self.rfile.read(size))
            key = self.headers.get("X-Scout-Profile", "")
            if self.path == "/import":
                key = library.add(args)
            spaces = library.all()
            if key not in spaces:
                return self.reply({"error": "Profile not found."}, status=404)
            space = spaces[key]
            if self.path == "/search":
                space.start(args)
            elif self.path == "/stop":
                space.stop.set()
            elif self.path == "/edit":
                space.edit(args)
            elif self.path == "/telegram":
                return self.reply(space.telegram(args))
            elif self.path == "/export":
                return self.reply(export(space.public()["jobs"]),
                                  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            elif self.path in ("/pause", "/disconnect", "/delete"):
                with space.lock:
                    if self.path == "/pause":
                        space.data["hours"] = 0
                    elif self.path == "/disconnect":
                        space.disconnect()
                    else:
                        space.data["jobs"].pop(args["id"])
                    space.save()
            elif self.path == "/quit" and not self.server.container:
                if any(item.busy for item in spaces.values()):
                    raise ValueError("Stop active searches in all profiles before quitting.")
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return self.reply({"quit": True})
            elif self.path not in ("/state", "/import"):
                return self.reply({}, status=404)
            names = {k: v.data["plan"]["name"] if k else "Main workspace" for k, v in spaces.items()}
            self.reply(dict(space.public(), version=VERSION, container=self.server.container,
                            profiles=names, profile_id=key))
        except ValueError as error:
            self.reply({"error": str(error)[:150]}, status=400)
        except (KeyError, TypeError, AttributeError):
            self.reply({"error": "Check the fields and refresh the page."}, status=400)
        except Exception:
            self.reply({"error": "Could not complete this action. Check your connection and storage."}, status=500)


def server(home, port, container=False):
    http = ThreadingHTTPServer(("0.0.0.0" if container else "127.0.0.1", port), Handler)
    http.container = container
    http.key = secrets.token_urlsafe(32)
    http.space = Workspace(home)
    http.library = Library(http.space)
    return http


def install(home):
    """Install only the frozen Windows distribution, without administrator access."""
    home.mkdir(parents=True, exist_ok=True)
    target = home / "MC Scout.exe"
    if Path(sys.executable).resolve() == target.resolve():
        return
    tmp = home / "MC Scout.new"
    shutil.copyfile(sys.executable, tmp)
    os.replace(tmp, target)
    for name in ("LICENSE", "THIRD_PARTY_NOTICES.txt"):
        shutil.copyfile(WEB.parents[1] / name, home / name)
    command = r"""$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Programs')) 'MC Scout.lnk'))
$link.TargetPath = $env:SCOUT_TARGET
$link.WorkingDirectory = Split-Path $env:SCOUT_TARGET
$link.Save()"""
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
                   env=dict(os.environ, SCOUT_TARGET=str(target)), check=True,
                   creationflags=subprocess.CREATE_NO_WINDOW)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--container", action="store_true")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--home", type=Path)
    args = parser.parse_args()
    home = args.home or Path(os.environ.get("LOCALAPPDATA", Path.home())) / "MC Scout"
    session = home / "session.txt"
    try:
        http = server(home, args.port, args.container)
    except OSError:
        if not args.headless and session.exists():
            if getattr(sys, "frozen", False) and sys.platform == "win32" and not args.home and (
                    Path(sys.executable).resolve() != (home / "MC Scout.exe").resolve()):
                import ctypes
                ctypes.windll.user32.MessageBoxW(
                    0, "MC Scout is already running. Choose Quit Scout in the open app, "
                    "then run this installer again to update.", "MC Scout", 64)
            key = session.read_text().strip()
            webbrowser.open(f"http://127.0.0.1:{args.port}/#{key}")
            return
        raise
    if getattr(sys, "frozen", False) and sys.platform == "win32" and not args.headless and not args.home:
        install(home)
    url = f"http://127.0.0.1:{http.server_port}/#{http.key}"
    session.unlink(missing_ok=True)
    with os.fdopen(os.open(session, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as handle:
        handle.write(http.key)
    if not args.headless:
        webbrowser.open(url)
    elif args.container:
        print("MC Scout ready. Run docker compose exec scout python -m scout.launch_url", flush=True)
    elif sys.stdout:
        print(url, flush=True)
    stop = threading.Event()

    def timer():
        while not stop.wait(60):
            for space in http.library.all().values():
                space.schedule()

    threading.Thread(target=timer, daemon=True).start()
    try:
        http.serve_forever()
    finally:
        stop.set()
        session.unlink(missing_ok=True)
        http.server_close()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        if getattr(sys, "frozen", False) and sys.platform == "win32":
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, "Could not start MC Scout. Close other copies and check "
                                            "that port 8765 and your local app folder are available.",
                                            "MC Scout", 16)
        else:
            raise
