"""Settings for hooks, so settings.py only has to add the groups.

groups() builds them; every row has refresh(), called whenever the Settings page is shown.
"""
from gi.repository import Adw, Gio, Gtk

from .common import CONF, flag_row


def _open_folder_row(title, subtitle, folder):
    row = Adw.ActionRow(title=title, subtitle=subtitle)
    button = Gtk.Button(label="Open", valign=Gtk.Align.CENTER)

    def open_folder(_button):
        folder.mkdir(parents=True, exist_ok=True)
        Gio.AppInfo.launch_default_for_uri(folder.as_uri(), None)

    button.connect("clicked", open_folder)
    row.add_suffix(button)
    row.refresh = lambda: None
    return row


def groups():
    hooks = Adw.PreferencesGroup(
        title="Hooks",
        description="Your own scripts run when the phone arrives or leaves, rings, or gets a text or "
                    "notification. See docs/hooks.md.")
    rows = [
        _open_folder_row("Hooks folder", "One folder per event, such as phone-arrive.d and sms.d.", CONF / "hooks"),
        flag_row("Pass message text to hooks",
                 "Lets hooks and D-Bus listeners see the text of texts and notifications. Without it they "
                 "get only who and which app.", "hooks-content-on", on_when_present=True),
    ]
    for row in rows:
        hooks.add(row)
    return [hooks], rows
