"""Settings for the browser extension's handoff, kept apart from settings.py so each stays small.

groups() builds them; every row has refresh(), called whenever the Settings page is shown.
"""
from gi.repository import Adw

from .common import flag_row


def groups():
    browser = Adw.PreferencesGroup(
        title="Browser",
        description="Send tabs to the phone with the Penger browser extension. See docs/browser.md.")
    handoff = flag_row("Continue on phone when I walk away",
                       "When your phone leaves, it offers the page you had open, or the video you were "
                       "watching where you left it. Asks the browser only at that moment. Needs the "
                       "extension and “Listen for my phone's Bluetooth beacon”.",
                       "handoff-on", on_when_present=True)
    browser.add(handoff)
    return [browser], [handoff]
