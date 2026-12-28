"""Show the current local Docker link only on demand, outside container logs."""
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen


def main():
    base = "http://127.0.0.1:8765/"
    key = Path("/data/session.txt").read_text().strip()
    request = Request(base + "state", headers={"X-Scout": key}, data=b"{}")
    with urlopen(request, timeout=3) as response:
        if not json.load(response)["container"]:
            raise SystemExit("Unexpected server")
    if "--check" not in sys.argv:
        print(base + "#" + key)


if __name__ == "__main__":
    main()
