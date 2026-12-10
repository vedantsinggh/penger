"""Settings for the features that follow you coming and going: "Was that you?", walk and talk, welcome back.

Kept apart from settings.py so each stays small. groups() returns (groups, rows); every row has
refresh(), called whenever the Settings page is shown.
"""
from gi.repository import Adw

from .common import flag_row


def groups():
    group = Adw.PreferencesGroup(
        title="When you come and go",
        description="These use the phone's Bluetooth beacon: needs “Tell the laptop when I'm close” on in the "
                    "phone app and “Listen for my phone's Bluetooth beacon” above.")
    rows = [
        flag_row("Was that you?",
                 "When the laptop is unlocked, or a wrong password is typed, while your phone is away, the phone "
                 "asks you, with a button to lock the laptop at once.",
                 "was-that-you-off", on_when_present=False),
    ]
    for row in rows:
        group.add(row)
    return [group], rows
