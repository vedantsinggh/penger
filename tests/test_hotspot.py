"""The hotspot advertiser runs its own GLib main context in a thread; its timers must be attached there."""
import re
import threading
import unittest
from pathlib import Path

import sys
DAEMON = Path(__file__).resolve().parent.parent / "daemon"
sys.path.insert(0, str(DAEMON))

import penger_hotspot


class TestAdvertiserTimers(unittest.TestCase):
    def test_after_fires_on_the_threads_own_context(self):
        from gi.repository import GLib
        fired = threading.Event()

        def run():
            ctx = GLib.MainContext()
            ctx.push_thread_default()
            loop = GLib.MainLoop(ctx)
            penger_hotspot._after(ctx, 20, fired.set)
            penger_hotspot._after(ctx, 500, loop.quit)
            loop.run()

        thread = threading.Thread(target=run)
        thread.start()
        thread.join(3)
        self.assertTrue(fired.is_set(), "timer never ran: it was attached to a context nobody iterates")

    def test_no_timers_on_the_global_default_context(self):
        # GLib.timeout_add/idle_add attach to the process-wide default context, which the service never runs
        source = (DAEMON / "penger_hotspot.py").read_text()
        self.assertEqual(re.findall(r"GLib\.(?:timeout_add|idle_add)\w*\(", source), [])


if __name__ == "__main__":
    unittest.main()
