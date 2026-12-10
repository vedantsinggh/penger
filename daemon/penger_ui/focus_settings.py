"""Settings for keeping the phone quiet: Do Not Disturb sync, desk mode, meetings, places, suspend.

Kept apart from settings.py so each feature adds its rows here. Every row is a flag file the
service watches, so a change takes effect at once.
"""
from gi.repository import Adw

from .common import flag_row


class FocusSettings:
    def __init__(self, page):
        self.page = page  # the SettingsPage, for its window (toasts)
        self.refreshers = []
        self.group = Adw.PreferencesGroup(
            title="Quiet and focus",
            description="The phone side needs “Do Not Disturb” allowed in the phone app.")
        self.add(flag_row("Keep Do Not Disturb in step",
                          "Do Not Disturb on the phone hides banners here, and Do Not Disturb here quiets the phone.",
                          "dnd-sync-off", on_when_present=False))
        self.add(flag_row("Desk mode",
                          "While your phone is beside the laptop and you are using it, the phone keeps quiet and "
                          "its notifications show here. Needs the phone's Bluetooth beacon.",
                          "desk-off", on_when_present=False))

    def add(self, row):
        self.group.add(row)
        if hasattr(row, "refresh"):
            self.refreshers.append(row.refresh)
        return row

    def shown(self):
        for refresh in self.refreshers:
            refresh()
