"""Base classes and capability definitions for desktop environment abstractions."""
from typing import Any, Callable, List, Optional
from pathlib import Path


class DesktopCapabilities:
    """Explicit capability flags and diagnostic notes for a desktop environment."""

    def __init__(
        self,
        desktop_name: str,
        session_type: str,
        supports_screen_lock: bool = False,
        supports_screen_unlock: bool = False,
        supports_idle_detection: bool = False,
        supports_clipboard_read: bool = False,
        supports_clipboard_write: bool = False,
        supports_clipboard_watch: bool = False,
        supports_file_manager_integration: bool = False,
        file_manager_name: str = "",
        lock_notes: str = "",
        unlock_notes: str = "",
        idle_notes: str = "",
        clipboard_notes: str = "",
        file_manager_notes: str = "",
    ):
        self.desktop_name = desktop_name
        self.session_type = session_type
        self.supports_screen_lock = supports_screen_lock
        self.supports_screen_unlock = supports_screen_unlock
        self.supports_idle_detection = supports_idle_detection
        self.supports_clipboard_read = supports_clipboard_read
        self.supports_clipboard_write = supports_clipboard_write
        self.supports_clipboard_watch = supports_clipboard_watch
        self.supports_file_manager_integration = supports_file_manager_integration
        self.file_manager_name = file_manager_name
        self.lock_notes = lock_notes
        self.unlock_notes = unlock_notes
        self.idle_notes = idle_notes
        self.clipboard_notes = clipboard_notes
        self.file_manager_notes = file_manager_notes

    def as_dict(self) -> dict:
        return {
            "desktop_name": self.desktop_name,
            "session_type": self.session_type,
            "supports_screen_lock": self.supports_screen_lock,
            "supports_screen_unlock": self.supports_screen_unlock,
            "supports_idle_detection": self.supports_idle_detection,
            "supports_clipboard_read": self.supports_clipboard_read,
            "supports_clipboard_write": self.supports_clipboard_write,
            "supports_clipboard_watch": self.supports_clipboard_watch,
            "supports_file_manager_integration": self.supports_file_manager_integration,
            "file_manager_name": self.file_manager_name,
            "lock_notes": self.lock_notes,
            "unlock_notes": self.unlock_notes,
            "idle_notes": self.idle_notes,
            "clipboard_notes": self.clipboard_notes,
            "file_manager_notes": self.file_manager_notes,
        }

    def __repr__(self) -> str:
        return (
            f"<DesktopCapabilities desktop={self.desktop_name!r} session={self.session_type!r} "
            f"lock={self.supports_screen_lock} unlock={self.supports_screen_unlock} "
            f"idle={self.supports_idle_detection} clip_watch={self.supports_clipboard_watch} "
            f"fm={self.file_manager_name!r}>"
        )


class DesktopEnvironment:
    """Abstract interface for desktop-specific operations."""

    def name(self) -> str:
        """Name of the desktop environment (e.g. 'GNOME', 'KDE Plasma')."""
        raise NotImplementedError

    def session_type(self) -> str:
        """Session type ('wayland', 'x11', or 'unknown')."""
        raise NotImplementedError

    def capabilities(self) -> DesktopCapabilities:
        """Returns the detected runtime capabilities for this environment."""
        raise NotImplementedError

    # ---- Session Management ----

    def is_screen_locked(self) -> bool:
        """Returns True if the screen is locked, False if unlocked.
        When status cannot be verified, returns True for safety to avoid unwanted actions."""
        raise NotImplementedError

    def lock_screen(self) -> bool:
        """Requests that the desktop lock the screen. Returns True if request succeeded."""
        raise NotImplementedError

    def unlock_session(self) -> bool:
        """Requests that the session be unlocked if supported. Returns True if requested."""
        raise NotImplementedError

    def idle_seconds(self) -> Optional[float]:
        """Returns seconds since last user input, or None if unsupported or unavailable.
        Never return 0 or fabrications when unsupported."""
        raise NotImplementedError

    # ---- Clipboard Synchronization ----

    def get_clipboard_text(self) -> Optional[str]:
        """Reads current clipboard text, or None if unavailable/unsupported."""
        raise NotImplementedError

    def set_clipboard_text(self, text: str) -> bool:
        """Sets clipboard text. Returns True on success."""
        raise NotImplementedError

    def watch_clipboard(
        self,
        on_change: Callable[[str], None],
        is_enabled: Callable[[], bool],
        max_body: int = 1024 * 1024,
    ) -> Any:
        """Starts a background watcher for clipboard changes.
        When new text is copied (and not sensitive/echo), calls on_change(text).
        Returns a thread or watcher handle."""
        raise NotImplementedError

    # ---- File Manager Integration ----

    def install_file_manager_integration(self, repo_dir: Path, data_dir: Path) -> List[str]:
        """Installs desktop-appropriate file manager integrations. Returns list of installed paths."""
        raise NotImplementedError

    def uninstall_file_manager_integration(self, data_dir: Path) -> List[str]:
        """Uninstalls file manager integrations. Returns list of removed paths."""
        raise NotImplementedError
