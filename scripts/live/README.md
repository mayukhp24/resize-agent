# Live view of Claude's work on the laptop

Every Claude session on the laptop writes what it does to `~/resize-agent-logs/live.log`. Each command shows up as it
starts, with one plain line on what it does and why. Its output and result follow when it finishes. File edits show as
one line each. This lets Mayukh follow the work as it happens and revise from it before the viva.

## Watch it
```bash
cd ~/resize-agent && git pull
bash scripts/live/watch.sh
```
Keep that terminal open beside you. Ctrl+C closes the view, and the log keeps filling. To scroll back or search,
run `less -R ~/resize-agent-logs/live.log` (type `/` to search and `q` to quit).

After the first `git pull` that brings this in, stop `claude remote-control` with Ctrl+C and start it again
(`claude remote-control --spawn worktree`). Then every new session has the hook.

## What you see
```
02:05:12 rc-EJksw ▶ Read the heap flag in the pod to check the change worked
         $ kubectl exec java-app -- jcmd 1 VM.flags | grep SoftMax
           -XX:SoftMaxHeapSize=536870912
02:05:13 rc-EJksw ✓ ok (0.8 s)
02:05:20 rc-EJksw ✎ edited manifests/java-app.yaml
```
- `▶` means a command is starting. The text after it is Claude's reason, and the `$` line is the exact command.
- Indented lines are the command's output. Long output shows the first 15 and the last 10 lines. Claude still sees
  all of it.
- `✓ ok` and `✗ failed (exit N)` show how the command ended, and how long it ran.
- `✎` means Claude created or edited a file.
- The tag after the time tells sessions apart when two threads work at once. `rc-xxxxx` is a project thread's
  session (the end of its worktree name, `.claude/worktrees/bridge-cse_…xxxxx`). `main-xxxx` is a session started in
  `~/resize-agent` itself.
- A `▶` with no result yet means the command is still running, is waiting for permission, or was blocked.

## How it works
- `.claude/settings.json` registers `live_log.py` as a Claude Code
  [hook](https://code.claude.com/docs/en/hooks). Claude Code runs it before every Bash command and after every
  Bash command or file edit. No session has to remember to use it.
- The hook only appends to the log. It never blocks or changes a command. Commands run exactly as before, inside
  Claude's own process, so Claude still can't use sudo (D-009).
- It does nothing where `~/resize-agent-logs/` doesn't exist, such as cloud sessions or Windows.
- Output appears when a command finishes, not line by line. Long runs, such as experiments, will write their own
  progress logs under `~/resize-agent-logs/` as well.
- Claude Code ignores a repository's hooks in a folder you haven't trusted. `~/resize-agent` is trusted because you
  ran `claude` there and said yes.

## Notes
- The log stays on the laptop, outside the repo, readable only by your account. It holds whatever commands print, so
  don't commit it or share it as it is. You can delete it any time, and it starts again.
- To turn the log off, remove the `hooks` block from `.claude/settings.json` in a PR.
