"""
Single-run lock.

Runs take a while and there are two scheduled slots plus manual runs, so two
processes can easily overlap. Both would write master_jobs.json and the loser
would clobber the winner. This makes the second one exit cleanly instead.

Stale locks (crashed run, killed process) are reclaimed automatically.
"""

import json
import os

import time
from datetime import datetime

from .settings import P

HERE = P.data_dir
LOCK = os.path.join(HERE, ".run.lock")
STALE_AFTER = 3 * 3600     # a run that claims to be 3h old is dead


def _pid_alive(pid):
    """
    Is this pid still running?

    NEVER use os.kill(pid, 0) here. On Windows os.kill does not probe - for any
    signal other than CTRL_C_EVENT/CTRL_BREAK_EVENT it calls TerminateProcess,
    so the "check" would kill the very run we are trying to protect.
    """
    if not pid:
        return False
    pid = int(pid)

    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not h:
            return False                      # gone, or not ours to inspect
        try:
            code = wintypes.DWORD()
            if k32.GetExitCodeProcess(h, ctypes.byref(code)):
                return code.value == STILL_ACTIVE
            return True                       # can't tell - assume alive
        finally:
            k32.CloseHandle(h)

    try:
        os.kill(pid, 0)                       # POSIX: this really is a probe
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True                           # exists, owned by someone else
    except OSError:
        return False


def acquire():
    """Return (True, '') if we hold the lock, else (False, reason)."""
    if os.path.exists(LOCK):
        try:
            with open(LOCK, encoding="utf-8") as f:
                info = json.load(f)
        except (json.JSONDecodeError, OSError):
            info = {}
        age = time.time() - info.get("started_ts", 0)
        if age < STALE_AFTER and _pid_alive(info.get("pid")):
            return False, (f"another run (pid {info.get('pid')}) started "
                           f"{info.get('started')} is still going")
        # stale - take it over
    try:
        with open(LOCK, "w", encoding="utf-8") as f:
            json.dump({"pid": os.getpid(),
                       "started": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                       "started_ts": time.time()}, f)
        return True, ""
    except OSError as e:
        return False, f"could not write lock: {e}"


def release():
    try:
        os.remove(LOCK)
    except OSError:
        pass
