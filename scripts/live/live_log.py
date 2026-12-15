#!/usr/bin/env python3
"""Claude Code hook: log each command and file edit to a file Mayukh watches live.

Registered in .claude/settings.json for PreToolUse (Bash), PostToolUse (Bash, Edit, Write,
NotebookEdit) and PostToolUseFailure (Bash). Claude Code passes the event as JSON on stdin.
This script appends a few lines to ~/resize-agent-logs/live.log and nothing else: it prints
nothing and always exits 0, so it can't block or change what Claude does. It does nothing where
~/resize-agent-logs/ doesn't exist (cloud sessions, Windows).

View the log with scripts/live/watch.sh. How-to: scripts/live/README.md.
"""
import datetime
import json
import os
import re
import sys

LOG_DIR = os.path.expanduser("~/resize-agent-logs")
LOG = os.environ.get("RESIZE_LIVE_LOG") or os.path.join(LOG_DIR, "live.log")
CMD_LINES = 12      # lines of a long command to show
HEAD, TAIL = 15, 10  # lines of output to show: the first HEAD and the last TAIL
LINE_CHARS = 300     # longest output line shown

DIM, BOLD, OFF = "\033[2m", "\033[1m", "\033[0m"
CYAN, YELLOW, GREEN, RED, MAGENTA = "\033[36m", "\033[33m", "\033[32m", "\033[31m", "\033[35m"
PAD = " " * 9  # lines under a header line up after the time


def who(ev):
    """Short tag that tells sessions apart: from its worktree (one per project thread), else main + session id."""
    for path in (os.environ.get("CLAUDE_PROJECT_DIR", ""), ev.get("cwd", "")):
        m = re.search(r"/\.claude/worktrees/([^/]+)", path)
        if m:
            name = m.group(1)
            # Remote Control names each worktree bridge-cse_<long id>; the id's last 5 characters are enough.
            return "rc-" + name[-5:] if name.startswith("bridge-") else name[:24]
    return "main-" + str(ev.get("session_id", ""))[:4]


def clean(text):
    """Split output into lines as a terminal would show them (a carriage return overwrites the line)."""
    out = []
    for line in str(text).splitlines():
        line = line.rsplit("\r", 1)[-1]
        if len(line) > LINE_CHARS:
            line = line[:LINE_CHARS] + " …"
        out.append(line)
    return out


def trim(lines, head, tail, what):
    if len(lines) <= head + tail + 1:
        return lines
    hidden = len(lines) - head - tail
    return lines[:head] + [f"{DIM}… {hidden} more {what} not shown …{OFF}"] + (lines[-tail:] if tail else [])


def note(*parts):
    """' (a, b)' from the non-empty parts, or ''."""
    parts = [p for p in parts if p]
    return f" ({', '.join(parts)})" if parts else ""


def took(ev):
    ms = ev.get("duration_ms")
    return f"{ms / 1000:.1f} s" if isinstance(ms, (int, float)) else ""


def short_path(path):
    root = os.environ.get("CLAUDE_PROJECT_DIR", "")
    if root and path.startswith(root.rstrip("/") + "/"):
        return path[len(root.rstrip("/")) + 1:]
    home = os.path.expanduser("~")
    return "~" + path[len(home):] if path.startswith(home + "/") else path


def entry(ev):
    """The lines to append for one hook event, or [] for events we don't show."""
    event, tool = ev.get("hook_event_name"), ev.get("tool_name")
    inp = ev.get("tool_input") or {}
    head = f"{DIM}{datetime.datetime.now():%H:%M:%S}{OFF} {MAGENTA}{who(ev)}{OFF}"

    if tool == "Bash" and event == "PreToolUse":
        why = (inp.get("description") or "").strip() or "(no description given)"
        cmd = trim(str(inp.get("command", "")).splitlines() or [""], CMD_LINES, 0, "lines of the command")
        lines = ["", f"{head} {BOLD}{CYAN}▶ {why}{OFF}"]
        lines += [f"{PAD}{DIM if c.startswith(DIM) else YELLOW}{'$' if i == 0 else ' '} {c}{OFF}" for i, c in enumerate(cmd)]
        if inp.get("run_in_background"):
            lines.append(f"{PAD}{DIM}(runs in the background){OFF}")
        return lines

    if tool == "Bash" and event == "PostToolUse":
        resp = ev.get("tool_response")
        if isinstance(resp, dict):
            out = clean(resp.get("stdout") or "") + clean(resp.get("stderr") or "")
            stopped = resp.get("interrupted")
        else:
            out, stopped = clean(resp or ""), False
        if stopped:
            status = f"{RED}■ stopped before it finished{note(took(ev))}{OFF}"
        elif inp.get("run_in_background"):
            status = f"{GREEN}↪ started in the background{OFF}"
        else:
            status = f"{GREEN}✓ ok{note(took(ev))}{OFF}"
        return [f"{PAD}  {o}" for o in trim(out, HEAD, TAIL, "lines")] + [f"{head} {status}"]

    if tool == "Bash" and event == "PostToolUseFailure":
        err = clean(ev.get("error") or "")
        m = re.match(r"Exit code (\d+)$", err[0]) if err else None
        if m:
            err = err[1:]
        if ev.get("is_interrupt"):
            status = f"{RED}■ interrupted{note(took(ev))}{OFF}"
        else:
            status = f"{RED}✗ failed{note(m and f'exit {m.group(1)}', took(ev))}{OFF}"
        return [f"{PAD}  {o}" for o in trim(err, HEAD, TAIL, "lines")] + [f"{head} {status}"]

    if tool in ("Edit", "Write", "NotebookEdit") and event == "PostToolUse":
        path = inp.get("file_path") or inp.get("notebook_path") or "?"
        resp = ev.get("tool_response")
        verb = "created" if isinstance(resp, dict) and resp.get("type") == "create" else "edited"
        return [f"{head} ✎ {verb} {short_path(path)}"]

    return []


def write(lines):
    import fcntl  # Linux only; imported here so the script stays harmless elsewhere

    fd = os.open(LOG, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        st = os.fstat(f.fileno())
        today = datetime.date.today()
        if st.st_size == 0 or datetime.date.fromtimestamp(st.st_mtime) != today:
            f.write(f"\n{BOLD}──────── {today:%a %d %b %Y} ────────{OFF}\n")
        f.write("\n".join(lines) + "\n")
        f.flush()


def main():
    if not os.path.isdir(os.path.dirname(LOG)):
        return
    lines = entry(json.load(sys.stdin))
    if lines:
        write(lines)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # a logging problem must never get in Claude's way
        pass
    sys.exit(0)
