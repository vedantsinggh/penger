"""Lightweight StatusNotifierItem system tray indicator for penger.

Compatible with both KDE Plasma (native StatusNotifierWatcher) and GNOME (via AppIndicator extension).
Exposes connection status, quick actions, settings launcher, and presence diagnostics.
"""
import os
import subprocess
import sys
from pathlib import Path

import gi

gi.require_version("Gio", "2.0")
gi.require_version("GLib", "2.0")
from gi.repository import Gio, GLib  # noqa: E402


CONF = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "penger"
REPO = Path(__file__).resolve().parent.parent
BUS_NAME = "app.penger.Tray"  # owning it keeps a second tray icon from appearing
QUIT_ID = 12

SNI_XML = """<node>
  <interface name="org.kde.StatusNotifierItem">
    <property name="Category" type="s" access="read"/>
    <property name="Id" type="s" access="read"/>
    <property name="Title" type="s" access="read"/>
    <property name="Status" type="s" access="read"/>
    <property name="IconName" type="s" access="read"/>
    <property name="OverlayIconName" type="s" access="read"/>
    <property name="AttentionIconName" type="s" access="read"/>
    <property name="AttentionMovieName" type="s" access="read"/>
    <property name="ItemIsMenu" type="b" access="read"/>
    <property name="Menu" type="o" access="read"/>
    <method name="ContextMenu">
      <arg type="i" name="x" direction="in"/>
      <arg type="i" name="y" direction="in"/>
    </method>
    <method name="Activate">
      <arg type="i" name="x" direction="in"/>
      <arg type="i" name="y" direction="in"/>
    </method>
    <method name="SecondaryActivate">
      <arg type="i" name="x" direction="in"/>
      <arg type="i" name="y" direction="in"/>
    </method>
    <method name="Scroll">
      <arg type="i" name="delta" direction="in"/>
      <arg type="s" name="orientation" direction="in"/>
    </method>
    <signal name="NewTitle"/>
    <signal name="NewIcon"/>
    <signal name="NewAttentionIcon"/>
    <signal name="NewOverlayIcon"/>
    <signal name="NewToolTip"/>
    <signal name="NewStatus">
      <arg type="s" name="status"/>
    </signal>
  </interface>
</node>"""

DBUSMENU_XML = """<node>
  <interface name="com.canonical.dbusmenu">
    <method name="GetLayout">
      <arg type="i" name="parentId" direction="in"/>
      <arg type="i" name="recursionDepth" direction="in"/>
      <arg type="as" name="propertyNames" direction="in"/>
      <arg type="u" name="revision" direction="out"/>
      <arg type="(ia{sv}av)" name="layout" direction="out"/>
    </method>
    <method name="GetGroupProperties">
      <arg type="ai" name="ids" direction="in"/>
      <arg type="as" name="propertyNames" direction="in"/>
      <arg type="a(ia{sv})" name="properties" direction="out"/>
    </method>
    <method name="GetProperty">
      <arg type="i" name="id" direction="in"/>
      <arg type="s" name="name" direction="in"/>
      <arg type="v" name="value" direction="out"/>
    </method>
    <method name="Event">
      <arg type="i" name="id" direction="in"/>
      <arg type="s" name="eventId" direction="in"/>
      <arg type="v" name="data" direction="in"/>
      <arg type="u" name="timestamp" direction="in"/>
    </method>
    <signal name="LayoutUpdated">
      <arg type="u" name="revision"/>
      <arg type="i" name="parent"/>
    </signal>
  </interface>
</node>"""


class PengerTray:
    def __init__(self):
        self.bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        self.menu_items = [
            (1, "Open Penger", True, lambda: self._app()),
            (2, "---", False, None),
            (3, "Texts", True, lambda: self._app("texts")),
            (4, "Send Files…", True, lambda: self._app("files")),
            (5, "Send Clipboard to Phone", True, lambda: self._cli("send")),
            (6, "Get Phone's Clipboard", True, lambda: self._cli("pull")),
            (7, "Ring My Phone", True, lambda: self._cli("ring")),
            (8, "---", False, None),
            (9, "Pair a Phone…", True, lambda: self._app("pair")),
            (10, "Settings", True, lambda: self._app("settings")),
            (11, "---", False, None),
            (QUIT_ID, "Hide Tray Icon", True, self._quit),
        ]

    def _app(self, page=None):
        subprocess.Popen([sys.executable, "-I", str(REPO / "daemon" / "penger_app.py"), *([page] if page else [])],
                         stdin=subprocess.DEVNULL, start_new_session=True)

    def _cli(self, command):
        subprocess.Popen([str(REPO / "bin" / "penger"), command], stdin=subprocess.DEVNULL, start_new_session=True)

    def _quit(self):
        if hasattr(self, "loop"):
            self.loop.quit()

    def _sni_method_call(self, _conn, _sender, _path, _iface, method, _params, invocation):
        if method == "Activate":
            self._app()
        invocation.return_value(None)

    def _sni_get_property(self, _conn, _sender, _path, _iface, prop):
        props = {
            "Category": GLib.Variant("s", "ApplicationStatus"),
            "Id": GLib.Variant("s", "penger"),
            "Title": GLib.Variant("s", "Penger"),
            "Status": GLib.Variant("s", "Active"),
            "IconName": GLib.Variant("s", "phone-symbolic"),
            "OverlayIconName": GLib.Variant("s", ""),
            "AttentionIconName": GLib.Variant("s", ""),
            "AttentionMovieName": GLib.Variant("s", ""),
            "ItemIsMenu": GLib.Variant("b", True),
            "Menu": GLib.Variant("o", "/MenuBar"),
        }
        return props.get(prop)

    def _dbusmenu_method_call(self, _conn, _sender, _path, _iface, method, params, invocation):
        if method == "GetLayout":
            children = []
            for item_id, label, enabled, _ in self.menu_items:
                props = {
                    "label": GLib.Variant("s", label),
                    "enabled": GLib.Variant("b", enabled),
                    "visible": GLib.Variant("b", True),
                }
                if label == "---":
                    props["type"] = GLib.Variant("s", "separator")
                children.append(GLib.Variant("(ia{sv}av)", (item_id, props, [])))

            root_props = {"children-display": GLib.Variant("s", "submenu")}
            layout = GLib.Variant("(ia{sv}av)", (0, root_props, children))
            invocation.return_value(GLib.Variant("(u(ia{sv}av))", (1, layout)))
        elif method == "Event":
            item_id, event_type, _data, _time = params.unpack()
            if event_type == "clicked":
                for mid, _, _, handler in self.menu_items:
                    if mid == item_id and handler:
                        handler()
                        break
            invocation.return_value(None)
        elif method == "GetGroupProperties":
            invocation.return_value(GLib.Variant("(a(ia{sv}))", ([])))
        elif method == "GetProperty":
            invocation.return_value(GLib.Variant("(v)", (GLib.Variant("s", ""),)))

    def run(self):
        owned = self.bus.call_sync(
            "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "RequestName",
            GLib.Variant("(su)", (BUS_NAME, 4)), GLib.VariantType("(u)"),  # 4 = DO_NOT_QUEUE
            Gio.DBusCallFlags.NONE, 2000, None).unpack()[0]
        if owned != 1:  # 1 = PRIMARY_OWNER: another tray icon is already showing
            return
        sni_node = Gio.DBusNodeInfo.new_for_xml(SNI_XML).interfaces[0]
        dbusmenu_node = Gio.DBusNodeInfo.new_for_xml(DBUSMENU_XML).interfaces[0]

        self.bus.register_object(
            "/StatusNotifierItem", sni_node,
            self._sni_method_call, self._sni_get_property, None
        )
        self.bus.register_object(
            "/MenuBar", dbusmenu_node,
            self._dbusmenu_method_call, None, None
        )

        try:
            self.bus.call_sync(
                "org.kde.StatusNotifierWatcher", "/StatusNotifierWatcher",
                "org.kde.StatusNotifierWatcher", "RegisterStatusNotifierItem",
                GLib.Variant("(s)", ("/StatusNotifierItem",)), None,
                Gio.DBusCallFlags.NONE, 2000, None
            )
        except Exception as e:
            print(f"penger tray: StatusNotifierWatcher registration note: {e}", file=sys.stderr)

        self.loop = GLib.MainLoop()
        self.loop.run()


def main():
    PengerTray().run()


if __name__ == "__main__":
    main()
