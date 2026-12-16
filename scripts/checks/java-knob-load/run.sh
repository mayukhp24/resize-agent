#!/usr/bin/env bash
# Phase 2 gate (docs/CHECKLIST.md, D-006): under real load, does changing SoftMaxHeapSize change p99 latency or memory by more than
# the variation from run to run?   Run WITHOUT sudo:  bash scripts/checks/java-knob-load/run.sh [FOLDER]
# First set the speed limit for measured runs (D-018, docs/SETUP.md), close other apps and leave the laptop alone.
#
# Four rounds, each with a freshly started pod (2 CPU / 2Gi). In every round the heap limit is set live, with jcmd, to 512, 768, 1024
# and 1536 MiB (25, 37.5, 50 and 75% of the pod). The order is different each time: every value comes once in every place, and
# once right after every other value. At each value: 80 s for the memory to settle, then 60 s at 300 requests per second and 60 s at 600.
# Takes about 65 minutes. Writes experiments/results/<date>_java-knob-under-load/ and deletes the pod at the end.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../cluster/lib.sh"
need_user

here=$REPO_DIR/scripts/checks/java-knob-load
pod=java-knob
out=${1:-$REPO_DIR/experiments/results/$(date +%F)_java-knob-under-load}
rounds=("512 768 1024 1536" "768 1536 512 1024" "1024 512 1536 768" "1536 1024 768 512")
speed() { cat /sys/devices/system/cpu/intel_pstate/max_perf_pct; }
[ ! -e "$out" ] || die "$out already exists; pass another folder name"
[ "$(speed)" = 65 ] || die "the processor speed limit is $(speed), not 65 (docs/SETUP.md)"
mkdir -p "$out"
exec > >(tee "$out/run.log") 2>&1

stop_round() {
  [ -z "${sampler:-}" ] || { kill "$sampler" && wait "$sampler"; } 2>/dev/null || true
  sampler=
  kubectl delete pod "$pod" --ignore-not-found --wait=true > /dev/null
}
trap 'stop_round; kubectl delete configmap java-knob-src --ignore-not-found > /dev/null' EXIT
stop_round
kubectl delete configmap java-knob-src --ignore-not-found > /dev/null
kubectl create configmap java-knob-src --from-file="$here/App.java"

set_knob() {  # set_knob <MiB>: plain bytes, and read it back, because jcmd doesn't complain about a wrong value
  kubectl exec "$pod" -- jcmd 1 VM.set_flag SoftMaxHeapSize $(($1 * 1048576)) > /dev/null
  [ "$(kubectl exec "$pod" -- jcmd 1 VM.flags -all | awk '$2 == "SoftMaxHeapSize" {print $4}')" = $(($1 * 1048576)) ] || die "SoftMaxHeapSize was not set"
}
load() { bash "$REPO_DIR/scripts/loadgen/load.sh" "$url" "$@"; }   # load <rate> <seconds> <connections> <out>

echo "round,knob_mib,rate,start,end" > "$out/windows.csv"
for r in 1 2 3 4; do
  step "$(date +%T) Round $r of 4: ${rounds[r-1]}"
  kubectl apply -f "$here/pod.yaml"
  kubectl wait --for=condition=Ready "pod/$pod" --timeout=300s > /dev/null
  url=http://$(kubectl get pod "$pod" -o jsonpath='{.status.podIP}'):8080/
  curl -sf --retry 30 --retry-delay 1 --retry-all-errors "$url" > /dev/null
  [ "$r" != 1 ] || {
    echo "- Commit: $(git -C "$REPO_DIR" describe --always --dirty --abbrev=12)"
    echo "- Who / where: laptop"
    echo "- Runtime + app: java, scripts/checks/java-knob-load/App.java (300 MiB cache, 1 MiB garbage and about 2 ms of CPU per request); not one of the study's test apps"
    echo "- JVM: $(kubectl exec "$pod" -- jcmd 1 VM.version | tail -n +2 | paste -sd ' ')"
    echo "- JVM command: $(kubectl exec "$pod" -- jcmd 1 VM.command_line | grep '^jvm_args')"
    echo "- Resize: none, 2 CPU / 2Gi"
    echo "- Load: $(~/.local/bin/wrk2 -v 2>&1 | grep -o 'wrk [0-9][^ ]*'), 300 and 600 requests/s, 50 connections"
    echo "- Clock: governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor), power profile $(powerprofilesctl get), max_perf_pct $(speed)"
    echo "- Knob setting / policy: SoftMaxHeapSize set live to 512, 768, 1024 and 1536 MiB, orders: $(printf '%s; ' "${rounds[@]}")"
    echo "- Notes: times are Unix seconds. windows.csv lists the measured 60 s of every step."
  } > "$out/meta.md"
  python3 "$REPO_DIR/scripts/monitoring/cgroup_sampler.py" --pod "$pod" --out "$out/round${r}_cgroup.csv" & sampler=$!
  echo "warm up"
  load 600 60 50 "$out/round${r}_warmup"
  rm "$out/round${r}_warmup"*
  for knob in ${rounds[r-1]}; do
    echo "$(date +%T) heap limit $knob MiB"
    set_knob "$knob"
    for rate in 300 600; do
      seconds=$([ $rate = 300 ] && echo 142 || echo 72)         # the last 60 s count; the last 2 s are left out
      start=$(date +%s)
      load $rate $seconds 50 "$out/round${r}_${knob}_$rate"
      echo "$r,$knob,$rate,$((start + seconds - 62)),$((start + seconds - 2))" >> "$out/windows.csv"
    done
    [ "$(speed)" = 65 ] || die "the processor speed limit changed during the test"
  done
  restarts=$(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].restartCount} {.status.phase}')
  [ "$restarts" = "0 Running" ] || die "the pod did not survive the round: $restarts"
  kubectl logs "$pod" > "$out/round${r}_app.csv"
  kubectl exec "$pod" -- cat /tmp/gc.log | gzip > "$out/round${r}_gc.log.gz"
  stop_round
done

step "Result"
python3 "$here/summarize.py" "$out"
