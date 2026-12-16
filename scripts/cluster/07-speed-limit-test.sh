#!/usr/bin/env bash
# The sudo part of the processor speed test (scripts/checks/cpu-speed). Run by Mayukh:
#   sudo bash scripts/cluster/07-speed-limit-test.sh
#
# Only root may change the speed limit, and the test needs several values one after the other. While this script runs, it
# sets the value that the test asks for in a small text file, and nothing else. Only the seven values below are accepted.
# It ends when the test says "done", after 90 minutes, or when you press Ctrl-C or close the terminal.
# In every case it puts the limit back to 100 (normal speed) first.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
need_root

limit=/sys/devices/system/cpu/intel_pstate/max_perf_pct    # a kernel setting: highest speed, in percent
allowed=" 60 65 70 75 80 85 100 "
minutes=90
[ -e "$limit" ] || die "$limit doesn't exist: not an Intel processor with the intel_pstate driver"

start_log 07-speed-limit-test
request=${LOG_FILE%/*}/speed-limit.request                 # the test writes the wanted value here
running=${LOG_FILE%/*}/speed-limit.running                 # tells the test that this script is there

restore() {
  trap - EXIT
  echo 100 > "$limit"
  rm -f "$request" "$running"
  echo "$(date +%T) Speed limit is back to $(cat "$limit")% (normal). Finished."
}
trap restore EXIT
trap 'exit 1' INT TERM HUP

rm -f "$request" "$running"
echo $$ > "$running"
echo "Ready. The test starts by itself now. Leave this terminal open and the laptop alone until it says Finished."

end=$(( SECONDS + minutes * 60 ))
while [ "$SECONDS" -lt "$end" ]; do
  want=
  [ ! -f "$request" ] || read -r want < "$request" || true
  [ "$want" != "done" ] || exit 0
  if [[ $want =~ ^[0-9]+$ && $allowed == *" $want "* && $want != "$(cat "$limit")" ]]; then
    echo "$want" > "$limit"
    echo "$(date +%T) Speed limit set to $(cat "$limit")%"
  fi
  sleep 1
done
echo "$minutes minutes are over."
