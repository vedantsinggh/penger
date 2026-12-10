"""penger notify and penger done: what reaches the phone, and that done passes the exit code through."""
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "daemon"))

import penger_tasks as t


class Recorder:
    def __init__(self, status="delivered", fail=False):
        self.sent, self.status, self.fail = [], status, fail

    def __call__(self, kind, value):
        if self.fail:
            raise OSError("service down")
        self.sent.append((kind, json.loads(value)))
        return {"status": self.status}


class TestCheck(unittest.TestCase):
    def test_notify_shape(self):
        self.assertIsNone(t.check("notify", t.notification("Hi", "there")))
        self.assertTrue(t.check("notify", json.dumps({"title": ""})))
        self.assertTrue(t.check("notify", json.dumps({"title": "x" * 101})))
        self.assertTrue(t.check("notify", json.dumps({"title": "ok", "text": 5})))
        self.assertTrue(t.check("notify", "not json"))
        self.assertTrue(t.check("notify", "[1]"))

    def test_daemon_accepts_only_well_formed(self):
        import penger_daemon as d
        allowed = ("notify",)
        self.assertIsNone(d.check_item("notify", t.notification("Hi"), allowed))
        self.assertEqual(d.check_item("notify", "{}", allowed), "bad notification")


class TestDuration(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(t.duration(4.4), "4 s")
        self.assertEqual(t.duration(192), "3 min 12 s")
        self.assertEqual(t.duration(120), "2 min")
        self.assertEqual(t.duration(3900), "1 h 5 min")


class TestNotify(unittest.TestCase):
    def test_sends_text(self):
        push, said = Recorder(), []
        t.notify_cli(["build", "is", "green"], lambda m, failed=False: said.append(m), push)
        self.assertEqual(push.sent, [("notify", {"title": "build is green", "text": ""})])
        self.assertEqual(said, ["Sent to the phone."])

    def test_service_down(self):
        said = []
        t.notify_cli(["hi"], lambda m, failed=False: said.append((m, failed)), Recorder(fail=True))
        self.assertTrue(said[0][1])


class TestDone(unittest.TestCase):
    def test_success_and_exit_code(self):
        push = Recorder()
        self.assertEqual(t.run_command([sys.executable, "-c", "pass"], push), 0)
        self.assertTrue(push.sent[0][1]["title"].startswith("Finished: "))

    def test_failure_passes_the_code_through(self):
        push = Recorder()
        self.assertEqual(t.run_command([sys.executable, "-c", "raise SystemExit(3)"], push), 3)
        self.assertTrue(push.sent[0][1]["title"].startswith("Failed (exit 3): "))

    def test_missing_command_is_127(self):
        push = Recorder()
        with patch("sys.stderr"):
            self.assertEqual(t.run_command(["/nonexistent/penger-test"], push), 127)
        self.assertIn("exit 127", push.sent[0][1]["title"])

    def test_still_exits_with_the_code_when_the_service_is_down(self):
        with patch("sys.stderr"):
            self.assertEqual(t.run_command([sys.executable, "-c", "raise SystemExit(5)"], Recorder(fail=True)), 5)

    def test_reports_duration(self):
        times = iter([100.0, 292.0])
        title, text = t.done_message(["make"], 0, 192)
        self.assertEqual((title, text), ("Finished: make", "Took 3 min 12 s on the laptop."))
        push = Recorder()
        with patch.object(t.subprocess, "Popen") as popen:
            popen.return_value.wait.return_value = 0
            t.run_command(["make"], push, clock=lambda: next(times))
        self.assertEqual(push.sent[0][1]["text"], "Took 3 min 12 s on the laptop.")

    def test_never_uses_a_shell(self):
        with patch.object(t.subprocess, "Popen") as popen:
            popen.return_value.wait.return_value = 0
            t.run_command(["echo", "$HOME; rm -rf /"], Recorder())
        self.assertEqual(popen.call_args.args[0], ["echo", "$HOME; rm -rf /"])
        self.assertNotIn("shell", popen.call_args.kwargs)

    def test_done_cli_strips_the_separator(self):
        with patch.object(t, "run_command", return_value=4) as run, self.assertRaises(SystemExit) as end:
            t.done_cli(["--", "make", "-j8"], push=Recorder())
        self.assertEqual(run.call_args.args[0], ["make", "-j8"])
        self.assertEqual(end.exception.code, 4)


if __name__ == "__main__":
    unittest.main()
