#!/usr/bin/env bash
# Prepare the laptop for measured runs (D-018, D-023). Run by Mayukh after each boot, before the first measured run:
#   sudo bash scripts/cluster/08-measured-runs.sh          set up
#   sudo bash scripts/cluster/08-measured-runs.sh undo     back to normal (a reboot does the same)
#
# What it changes, all until the next reboot only (nothing is written to disk):
#   1. Processor speed limit 65% (D-018).
#   2. Everything except the test pods may only use CPUs 8 to 23: system services, the desktop and our own programs (Claude,
#      the samplers, wrk2), and the burstable and best-effort pods (monitoring, Kubernetes' own pods). CPUs 0 to 7 (performance
#      cores 0 to 3 with both their threads) stay free for the app, which holds itself on 0,2,4,6 with taskset. Test pods are
#      Guaranteed pods, which sit outside the two pod groups changed here.
#   3. Ubuntu's automatic updates paused: the two apt timers stopped, their services masked until reboot (Ubuntu's udev rule
#      61-apt.rules starts apt-daily.service whenever the charger comes back, e.g. after a power cut, 2026-12-21), and snap updates
#      held for 24 hours.
# The run driver (scripts/run/run.py) checks all of this and refuses to start a measured run otherwise.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
need_root

OTHERS="8-23"
UNITS="system.slice user.slice init.scope kubepods-burstable.slice kubepods-besteffort.slice"
limit=/sys/devices/system/cpu/intel_pstate/max_perf_pct
start_log 08-measured-runs

if [ "${1:-}" = undo ]; then
  step "Back to normal"
  echo 100 > "$limit"
  for u in $UNITS; do systemctl set-property --runtime "$u" AllowedCPUs= || echo "could not reset $u"; done
  systemctl unmask --runtime apt-daily.service apt-daily-upgrade.service || true
  systemctl start apt-daily.timer apt-daily-upgrade.timer
  snap refresh --unhold || true
else
  step "1. Processor speed limit 65% (D-018)"
  echo 65 > "$limit"

  step "2. Everything but the test pods on CPUs $OTHERS (D-023)"
  for u in $UNITS; do systemctl set-property --runtime "$u" AllowedCPUs="$OTHERS"; done

  step "3. Automatic updates paused"
  systemctl stop apt-daily.timer apt-daily-upgrade.timer
  systemctl mask --runtime apt-daily.service apt-daily-upgrade.service
  snap refresh --hold=24h
fi

step "Check"
echo "speed limit: $(cat "$limit")%"
for cg in system.slice user.slice init.scope kubepods.slice/kubepods-burstable.slice kubepods.slice/kubepods-besteffort.slice; do
  echo "$cg: CPUs $(cat /sys/fs/cgroup/$cg/cpuset.cpus.effective 2>/dev/null || echo 'all (no cpuset)')"
done
echo "apt timers: $(systemctl is-active apt-daily.timer apt-daily-upgrade.timer | tr '\n' ' ')"
echo "apt services: $(systemctl is-enabled apt-daily.service apt-daily-upgrade.service 2>/dev/null | tr '\n' ' ')"
snap refresh --time | grep -E '^(hold|next):' || true
echo "Done. Log: $LOG_FILE"
