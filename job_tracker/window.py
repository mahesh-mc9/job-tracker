"""
"Has this slot already run today?"

A laptop that is powered off at the scheduled time cannot be woken - Task
Scheduler can wake a machine from sleep or hibernate, but never from a full
shutdown. The practical answer is to also trigger on logon, so a run happens
whenever the machine is actually switched on.

That alone would run on every boot. This module keeps it to the intended two
runs a day: the day is split into a morning and an evening window, and a run is
skipped if that window has already produced one.

    laptop booted 09:15 -> morning window empty  -> runs
    booted again 11:40  -> morning already done  -> skips
    booted 20:30        -> evening window empty  -> runs
"""

from datetime import datetime

from . import store

# a run at or after this hour counts as the evening slot
EVENING_FROM = 13


def _slot(dt):
    return "AM" if dt.hour < EVENING_FROM else "PM"


def _parse(stamp):
    try:
        return datetime.strptime(str(stamp)[:19], store.STAMP)
    except (ValueError, TypeError):
        return None


def already_ran(now=None, history=None):
    """
    Return (ran_already, reason).

    True means a run already completed in today's current window, so this one
    should be skipped.
    """
    now = now or datetime.now()
    history = history if history is not None else store.load_history()
    slot = _slot(now)

    for h in reversed(history):
        when = _parse(h.get("run_at"))
        if not when:
            continue
        if when.date() != now.date():
            break                       # history is chronological; older days
        if _slot(when) == slot:
            return True, (f"the {slot} run already completed at "
                          f"{when:%H:%M} today")
    return False, f"no {slot} run yet today"


def should_run(now=None, history=None, force=False):
    if force:
        return True, "forced"
    ran, why = already_ran(now, history)
    return (not ran), why
