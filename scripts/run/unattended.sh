#!/usr/bin/env bash
# Run a campaign through the night with nobody at the laptop (D-023). No sudo.
#   systemd-run --user --unit=dataset --collect --same-dir bash scripts/run/unattended.sh scripts/run/campaigns/dataset-night1.txt
#   journalctl --user -u dataset -f        follow it;   systemctl --user stop dataset    stop it (the current run cleans up and is marked failed)
#
# 1. Waits until the browser is closed and the charger has been plugged in for 2 minutes without a break, then starts
#    scripts/run/campaign.py on the list. So it can be started before Mayukh closes Firefox: the first run starts 2 minutes after.
# 2. campaign.py stops when run.py refuses to start a run (the laptop isn't ready: on battery, browser open, ...). A power cut in the
#    60 s between two runs does that. Then this script waits again for 2 minutes of mains power with the browser closed and starts the
#    campaign again, which goes on where it stopped (folders that exist are skipped). A run that started and failed (for example on
#    battery during a power cut) is kept and marked failed by run.py; it is not redone here.
# 3. Stops when every run of the list has a folder, or after 20 starts (a refusal that doesn't go away, such as the speed limit lost
#    after a reboot, then costs 20 waits of about 2 minutes, not the whole night of tries).
# 4. Stops too, between two runs, when ~/resize-agent-logs/campaigns/stop-after-run is there (campaign.py's stop file).
# Its own lines go to stdout (the journal) and to ~/resize-agent-logs/campaigns/unattended.log.
set -uo pipefail
[ $# -eq 1 ] || { sed -n '2,16p' "$0" >&2; exit 2; }
list=$1
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
browsers='firefox|firefox-bin|Web Content|Isolated Web Co|chrome|chromium|chromium-browse'   # as run.py's BROWSERS
logfile=$HOME/resize-agent-logs/campaigns/unattended.log
stop_file=$HOME/resize-agent-logs/campaigns/stop-after-run
mkdir -p "$(dirname "$logfile")"
say() { echo "$(date '+%F %T') $*" | tee -a "$logfile"; }

on_mains() {
  local p
  for p in /sys/class/power_supply/*; do
    [ "$(cat "$p/type" 2>/dev/null)" = Mains ] && [ "$(cat "$p/online" 2>/dev/null)" = 1 ] && return 0
  done
  return 1
}

left() {   # runs of the list that have no folder yet
  python3 "$here/campaign.py" "$list" --dry 2>/dev/null | sed -n 's/.* \([0-9][0-9]*\) to go.*/\1/p' | head -1
}

say "unattended: $list, $(left) runs to go"
for start in $(seq 1 20); do
  ready=0 waited=0
  while [ "$ready" -lt 120 ]; do
    if on_mains && ! pgrep -x "$browsers" > /dev/null; then ready=$((ready + 5)); else ready=0; fi
    sleep 5
    waited=$((waited + 5))
    [ $((waited % 600)) -eq 0 ] && say "still waiting: $(on_mains && echo 'on mains' || echo 'on battery'), $(pgrep -x "$browsers" > /dev/null && echo 'browser open' || echo 'browser closed')"
  done
  [ -e "$stop_file" ] && { say "unattended: $stop_file is there; stopping"; exit 0; }
  say "start $start: mains for 2 min and no browser; starting the campaign"
  python3 "$here/campaign.py" "$list"
  n=$(left)
  [ -e "$stop_file" ] && { say "unattended: $stop_file is there; stopped with $n runs to go"; exit 0; }
  if [ "${n:-1}" = 0 ]; then
    say "unattended: every run of the list has a folder; done"
    exit 0
  fi
  say "the campaign stopped with $n runs to go (see the campaign log for why); waiting for mains power again"
  sleep 60
done
say "unattended: gave up after 20 starts with $(left) runs to go"
exit 1
