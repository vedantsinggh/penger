"""Small laptop -> phone messages from the command line.

  penger notify "text"        a notification on the phone
  penger done -- <cmd...>     run a command, then tell the phone how it went and how long it took

Both travel as a "notify" event over the existing event stream. The phone only ever displays them;
nothing in them is run or opened.
"""
import json
import subprocess
import sys
import time

MAX_TITLE = 100
MAX_TEXT = 1000


def check(kind, value):
    """An error string, or None if the event is well formed."""
    try:
        msg = json.loads(value)
    except ValueError:
        return f"bad {kind}"
    if not isinstance(msg, dict):
        return f"bad {kind}"
    if kind == "notify":
        title, text = msg.get("title"), msg.get("text", "")
        if not (isinstance(title, str) and 0 < len(title) <= MAX_TITLE and isinstance(text, str)
                and len(text) <= MAX_TEXT):
            return "bad notification"
    return None


def notification(title, text=""):
    return json.dumps({"title": title[:MAX_TITLE], "text": text[:MAX_TEXT]})


def duration(seconds):
    """'4 s', '3 min 12 s', '1 h 5 min'."""
    seconds = int(round(seconds))
    if seconds < 60:
        return f"{seconds} s"
    minutes, seconds = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes} min {seconds} s" if seconds else f"{minutes} min"
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h {minutes} min" if minutes else f"{hours} h"


def done_message(command, code, seconds):
    """(title, text) for a finished command."""
    shown = " ".join(command)
    shown = shown if len(shown) <= 60 else shown[:57] + "..."
    title = f"Finished: {shown}" if code == 0 else f"Failed (exit {code}): {shown}"
    return title, f"Took {duration(seconds)} on the laptop."


def send(value, push):
    """Hand a notify event to the service. Returns its delivery status, "refused", or None if it isn't running."""
    try:
        reply = push("notify", value)
    except Exception:  # the service isn't running
        return None
    if not isinstance(reply, dict) or "error" in reply:
        return "refused"  # e.g. a service older than this command
    return reply.get("status")


def default_push(kind, value):
    from penger_ui import client
    return client.push(kind, value)


def notify_cli(args, report, push=default_push):
    """`penger notify <text>`, or the text on standard input."""
    text = " ".join(args).strip()
    if not text and not sys.stdin.isatty():
        text = sys.stdin.read().strip()
    if not text:
        sys.exit("usage: penger notify <text>")
    title, _, rest = text.partition("\n")
    status = send(notification(title.strip()[:MAX_TITLE] or "Laptop", rest.strip()), push)
    if status is None:
        return report("Couldn't reach the Penger service; is it running?", failed=True)
    if status == "refused":
        return report("The Penger service refused that. Restart it if it was just updated.", failed=True)
    report("Sent to the phone." if status == "delivered" else "Phone not connected; it will get it when it "
           "reconnects in the next 10 minutes.")


def run_command(command, push=default_push, clock=time.monotonic):
    """Run command (a list, never through a shell), tell the phone, return its exit code."""
    began = clock()
    try:
        proc = subprocess.Popen(command)
    except OSError as e:
        print(f"penger done: {command[0]}: {e.strerror}", file=sys.stderr)
        code = 127
    else:
        while True:
            try:
                code = proc.wait()
                break
            except KeyboardInterrupt:  # Ctrl+C reached the command too; wait for it to finish going
                continue
        if code < 0:  # killed by a signal: report it as a shell would
            code = 128 - code
    title, text = done_message(command, code, clock() - began)
    status = send(notification(title, text), push)
    if status in (None, "refused"):
        why = "couldn't reach the Penger service" if status is None else "the Penger service refused it"
        print(f"penger done: {why}, so the phone wasn't told.", file=sys.stderr)
    return code


def done_cli(args, push=default_push):
    """`penger done -- <command...>`: exits with the command's own exit code."""
    if args and args[0] == "--":
        args = args[1:]
    if not args:
        sys.exit("usage: penger done -- <command> [args...]")
    sys.exit(run_command(args, push))
