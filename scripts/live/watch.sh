#!/usr/bin/env bash
# Live view of what Claude sessions do on the laptop. Leave it open in a terminal; Ctrl+C closes the view.
# Usage: bash scripts/live/watch.sh [N]   (N = lines of earlier log to show first, default 40)
# The log is written by scripts/live/live_log.py, a Claude Code hook (see .claude/settings.json and README.md here).
set -euo pipefail
log="${RESIZE_LIVE_LOG:-$HOME/resize-agent-logs/live.log}"
mkdir -p "$(dirname "$log")"
[ -e "$log" ] || install -m 600 /dev/null "$log"
printf 'Watching %s  (Ctrl+C to stop watching; the log keeps filling)\n' "$log"
exec tail -n "${1:-40}" -F "$log"
