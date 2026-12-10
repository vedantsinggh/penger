"""Lock the laptop when the paired phone walks away.

Decision logic only depends on four small functions (presence, lock state, idle time, lock), so
it can be tested with simulated phone movements. The rules are deliberately cautious:

  * it arms only after the phone has been seen near for a few seconds while the laptop was
    unlocked, so a dead or absent phone never locks you out of a session you started;
  * the phone must stay clearly away (weak signal) for LOCK_AFTER seconds, so a dip from your
    body shadowing the phone does not trigger it;
  * it never locks while you are actively using the machine (idle shorter than IDLE_BEFORE_LOCK);
  * after locking it disarms until the phone has been near again.
"""
import time

LOCK_DBM = -84            # weaker than this counts as away (the phone is still heard faintly in the next room)
RECOVER_DBM = -78         # stronger than this cancels an away countdown (hysteresis)
NEAR_DBM = -72            # stronger than this arms the lock (a phone beside the laptop can read -68)
ARM_SECONDS = 5           # near for this long before auto-lock is armed
LOCK_AFTER = 30           # away for this long before locking (the Settings page promises about half a minute)
SILENCE_SECONDS = 60      # not heard at all for this long also counts as away (normal gaps reach ~27 s)
IDLE_BEFORE_LOCK = 30     # do not lock while the user has touched the machine within this many seconds
                          # (reading a page for 10 s is still working at the laptop)


class AutoLock:
    def __init__(self, presence, is_locked, idle_seconds, lock, log=lambda *_: None, lock_after=lambda: LOCK_AFTER):
        self._presence, self._is_locked, self._idle, self._lock, self._log = presence, is_locked, idle_seconds, lock, log
        self._lock_after = lock_after  # shorter on a public network (penger_places)
        self.armed = False
        self._near_since = None
        self._away_since = None

    def tick(self, now=None):
        """Call about once a second. Returns "locked" if it locked the screen this tick."""
        now = time.monotonic() if now is None else now
        snap = self._presence()
        if snap is None or self._is_locked():
            self.armed, self._near_since, self._away_since = False, None, None
            return None
        rssi, seen_ago = snap.get("rssi"), snap.get("seen_seconds_ago")
        # away is judged on the strongest recent reading, not the median: a phone beside the laptop
        # fades to -90 dBm for a while, but one strong reading proves it is still here
        peak = snap.get("peak_rssi", rssi)

        # arming: the phone has to be close for a moment while we are unlocked
        if rssi is not None and rssi >= NEAR_DBM:
            self._near_since = self._near_since or now
            if not self.armed and now - self._near_since >= ARM_SECONDS:
                self.armed = True
                self._log("auto-lock armed: phone is near")
        else:
            self._near_since = None
        if not self.armed:
            return None

        weak = peak is not None and peak < LOCK_DBM
        silent = seen_ago is None or seen_ago > SILENCE_SECONDS
        if weak or silent:
            self._away_since = self._away_since or now
        elif peak is not None and peak > RECOVER_DBM:
            self._away_since = None
        if self._away_since is None or now - self._away_since < self._lock_after():
            return None

        idle = self._idle()
        if idle is not None and idle < IDLE_BEFORE_LOCK:
            return None  # you are at the keyboard: whatever the phone is doing, you are here
        self._log(f"locking: phone away for {now - self._away_since:.0f}s (signal {rssi}, idle {idle}s)")
        self.armed, self._away_since = False, None
        self._lock()
        return "locked"


# ---- the real inputs (Desktop abstraction) -----------------------------------------------
def _get_desktop():
    try:
        from .desktop import get_desktop
        return get_desktop()
    except (ImportError, ValueError):
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from desktop import get_desktop
        return get_desktop()


def screen_is_locked():
    return _get_desktop().is_screen_locked()


def idle_seconds():
    return _get_desktop().idle_seconds()


def lock_screen():
    return _get_desktop().lock_screen()

