"""Settings for the features that follow you around: left behind, last seen, @desk to-dos, time zone,
call notes, stand-up and reading mode. Kept apart from settings.py so each stays small.

groups() returns (groups, rows); every row has refresh(), called whenever the Settings page is shown.
"""
from gi.repository import Adw

from .common import flag_row


def groups():
    group = Adw.PreferencesGroup(
        title="Around you",
        description="Small helpers that react when you come, go, travel or take a call. Each one only "
                    "reacts to things Penger already notices, so they cost next to nothing.")
    rows = [
        flag_row("Warn me when I leave the laptop behind",
                 "The laptop sends a small Bluetooth beacon, and the phone says “Laptop left behind” when "
                 "you walk away from it anywhere but Home. Mark your home Wi-Fi as Home below. Needs the "
                 "switch on in the phone app too.", "left-behind-on", on_when_present=True),
    ]
    for row in rows:
        group.add(row)
    return [group], rows
