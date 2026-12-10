"""Settings groups for the battery and media features, kept apart from settings.py so each stays small.

groups() builds them; every row has refresh(), called whenever the Settings page is shown.
"""
from gi.repository import Adw

from .common import flag_row


def groups():
    battery = Adw.PreferencesGroup(
        title="Battery",
        description="Needs “Share battery with the laptop” on in the phone app.")
    rows = [
        flag_row("Battery alerts",
                 "Tells you here when the phone drops to 15%, and the phone when the laptop does.",
                 "battery-alerts-off", on_when_present=False),
        flag_row("Remind me to unplug the phone at 80%",
                 "Stopping a charge around 80% helps a phone's battery last longer.",
                 "battery-unplug-on", on_when_present=True),
    ]
    for row in rows:
        battery.add(row)
    return [battery], rows
