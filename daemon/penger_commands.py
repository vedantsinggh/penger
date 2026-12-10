"""`penger <command>` for the settings of the newer features, kept out of penger_daemon's main().

Each entry takes the command's arguments and a report(message, failed=False) function. The
settings are the same flag files the app and the tray use, and the service notices a change
at once (it watches the settings folder), so nothing needs restarting.
"""
import os
import sys
from pathlib import Path

CONF = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "penger"


def place(args, report):
    import penger_places
    penger_places.command(CONF)(args, report)


def switch(label, flag_name, on_when_present, usage):
    """A command that shows or flips one on/off flag file."""
    def command(args, report):
        flag = CONF / flag_name
        CONF.mkdir(parents=True, exist_ok=True)
        if args and args[0] in ("on", "off"):
            if (args[0] == "on") == on_when_present:
                flag.touch()
            else:
                flag.unlink(missing_ok=True)
        elif args:
            sys.exit(f"usage: penger {usage} [on|off]")
        report(f"{label} is {'on' if flag.exists() == on_when_present else 'off'}.")
    return command


COMMANDS = {
    "desk": switch("Desk mode (phone quiet while you work beside it)", "desk-off", False, "desk"),
    "meeting": switch("Quieting the phone while the camera or microphone is in use", "meeting-on", True, "meeting"),
    "place": place,
    "dnd-sync": switch("Keeping Do Not Disturb in step with the phone", "dnd-sync-off", False, "dnd-sync"),
}
