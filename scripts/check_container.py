"""Exercise a fresh, disposable Compose project. Never use a personal volume."""
import json
import subprocess
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = "http://127.0.0.1:8765/"


def compose(*args):
    return subprocess.check_output(["docker", "compose", *args], text=True).strip()


def key():
    url = compose("exec", "-T", "scout", "python", "-m", "scout.launch_url")
    assert url.startswith(BASE + "#")
    secret = url.split("#")[1]
    assert secret and secret not in compose("logs", "scout")
    return secret


def post(route, secret, **data):
    req = Request(BASE + route, data=json.dumps(data).encode(), headers={"X-Scout": secret})
    with urlopen(req, timeout=10) as response:
        if route == "export":
            assert response.read(2) == b"PK"
            return
        return json.load(response)


if __name__ == "__main__":
    assert compose("port", "scout", "8765") == "127.0.0.1:8765"
    assert compose("exec", "-T", "scout", "id", "-u") != "0"
    with urlopen(BASE, timeout=10) as page:
        assert b"MC Scout" in page.read()
    first = key()
    state = post("state", first)
    assert state["container"] and not state["jobs"] and not state["alerts"]
    result = post("edit", first, company="Fictional", title="Engineer", stage="Saved",
                  notes="Survives recreate", pay=0, currency="USD", location="", remote=True)
    job = result["jobs"][0]
    post("export", first)
    compose("up", "-d", "--force-recreate", "--wait", "--wait-timeout", "90")
    second = key()
    assert first != second
    try:
        post("state", first)
    except HTTPError as exc:
        assert exc.code == 403
    else:
        raise AssertionError("Previous session still works")
    assert post("state", second)["jobs"] == [job]
    assert not post("delete", second, id=job["id"])["jobs"]
    print("Container verified: local binding, non-root, launch, Excel, persistence and key rotation.")
