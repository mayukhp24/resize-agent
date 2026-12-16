#!/usr/bin/env bash
# Phase 2 check (docs/CHECKLIST.md): does a running Go app pick up new CPU and memory after an in-place pod resize?
# CPU: does GOMAXPROCS follow by itself? Memory: can the limit (GOMEMLIMIT) be changed while the app runs, does Go obey
# it, and in which order are the steps safe?  Run WITHOUT sudo:  bash scripts/checks/go-runtime/run.sh
#
# Takes about 6 minutes. Writes experiments/results/<date>_go-gomaxprocs-gomemlimit/ and deletes the pod at the end.
# Ends with a PASS/FAIL line per check; the exit code is 0 only if all pass.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../cluster/lib.sh"
need_user

here=$REPO_DIR/scripts/checks/go-runtime
pod=go-runtime
MIB=1048576
out=${1:-$REPO_DIR/experiments/results/$(date +%F)_go-gomaxprocs-gomemlimit}
[ ! -e "$out" ] || die "$out already exists; pass another folder name"
mkdir -p "$out"
exec > >(tee "$out/run.log") 2>&1

cleanup() {
  [ -z "${sampler:-}" ] || kill "$sampler" 2>/dev/null || true
  kubectl delete pod "$pod" --ignore-not-found --wait=true > /dev/null
  kubectl delete configmap go-runtime-src --ignore-not-found > /dev/null
}
trap cleanup EXIT

mark() { echo "$(date +%s),$1" >> "$out/events.csv"; step "$(date +%T) $1"; }   # mark <what just started>
app() { curl -sf "$url/set?$1"; }                                               # app <setting=value>, see main.go
memlimit() { app "memlimit=$(($1 * MIB))"; }                                     # memlimit <MiB>
resize() {  # resize <cpu> <memory>
  kubectl patch pod "$pod" --subresource resize --patch \
    "{\"spec\":{\"containers\":[{\"name\":\"go\",\"resources\":{\"requests\":{\"cpu\":\"$1\",\"memory\":\"$2\"},\"limits\":{\"cpu\":\"$1\",\"memory\":\"$2\"}}}]}}"
}
wait_limit() {  # wait_limit <MiB>: until the container's memory limit has changed
  for _ in $(seq 900); do [ "$(cat "$cg/memory.max")" = $(($1 * MIB)) ] && return; sleep 0.1; done
  die "memory limit did not become $1 MiB in 90 s"
}
wait_used_below() {  # wait_used_below <MiB>: until the container uses less memory than that
  for _ in $(seq 300); do [ "$(cat "$cg/memory.current")" -lt $(($1 * MIB)) ] && return; sleep 0.1; done
  die "memory use did not fall below $1 MiB in 30 s"
}

# One row per second, read from the host so it adds no load inside the pod. CPU columns are running totals.
sample_cgroup() {
  echo "time,cpu_max,cpu_usage_us,cpu_periods,cpu_throttled_periods,memory_max_mib,memory_current_mib,anon_mib,oom_kill"
  while sleep 1; do
    awk -v t="$(date +%s.%N)" -v m=$MIB '
      FILENAME ~ /cpu.max$/        {cpu = $1 "/" $2}
      FILENAME ~ /memory.max$/     {max = $1 / m}
      FILENAME ~ /memory.current$/ {cur = $1 / m}
      $1 == "usage_usec" {use = $2}  $1 == "nr_periods" {per = $2}  $1 == "nr_throttled" {thr = $2}
      $1 == "anon" {anon = $2 / m}  $1 == "oom_kill" {oom = $2}
      END {printf "%.2f,%s,%s,%d,%d,%d,%d,%d,%d\n", t, cpu, use, per, thr, max, cur, anon, oom}' \
      "$cg"/cpu.max "$cg"/cpu.stat "$cg"/memory.max "$cg"/memory.current "$cg"/memory.stat "$cg"/memory.events 2>/dev/null || break
  done
}

cleanup
echo "time,event" > "$out/events.csv"
kubectl create configmap go-runtime-src --from-file="$here/main.go" --from-file="$here/go.mod"
kubectl apply -f "$here/pod.yaml"
kubectl wait --for=condition=Ready "pod/$pod" --timeout=300s
url=http://$(kubectl get pod "$pod" -o jsonpath='{.status.podIP}'):8080
curl -sf --retry 30 --retry-delay 1 --retry-all-errors "$url/set"
cid=$(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].containerID}')
cg=$(find /sys/fs/cgroup/kubepods.slice -type d -name "cri-containerd-${cid#containerd://}.scope")
[ -n "$cg" ] || die "container cgroup not found"
sample_cgroup > "$out/cgroup.csv" & sampler=$!

{
  echo "- Commit: $(git -C "$REPO_DIR" describe --always --dirty --abbrev=12)"
  echo "- Who / where: laptop"
  echo "- Runtime + app: go, scripts/checks/go-runtime/main.go (pure CPU work, then 300 MiB live + 200 MiB/s garbage); a check, not one of the study's test apps"
  echo "- Version: $(kubectl logs "$pod" -c build | tail -1 | sed 's/.*: //'), go.mod says $(grep '^go ' "$here/go.mod")"
  echo "- Resize, in place: CPU 1, 2, 2.5, 4, 2, 4, 1, 0.4, 0.8, 1; then 1 CPU / 1Gi to 4 CPU / 2Gi and back, twice"
  echo "- Load: built into the app"
  echo "- Knob setting / policy: GOMAXPROCS left to Go except in the pinned steps; memory limit and GOGC set by hand-written steps, see events.csv"
  echo "- Notes: one run, to check the mechanism; not a performance measurement. Times are Unix seconds, milliseconds in changes.csv."
} > "$out/meta.md"

# CPU part: 8 goroutines that only compute, so the app takes every CPU it is allowed to use.
app cpu=8 ; sleep 2
mark "cpu_1"                                      ; sleep 12
mark "cpu_2"          ; resize 2 1Gi              ; sleep 12
mark "cpu_2.5"        ; resize 2500m 1Gi          ; sleep 12
mark "cpu_4"          ; resize 4 1Gi              ; sleep 12
mark "cpu_2_again"    ; resize 2 1Gi              ; sleep 12
mark "pinned_cpu_4"   ; app maxprocs=2            ; resize 4 1Gi; sleep 12
mark "unpinned_cpu_4" ; app maxprocs=default      ; sleep 12
mark "cpu_1_again"    ; resize 1 1Gi              ; sleep 12
mark "cpu_0.4"        ; resize 400m 1Gi           ; sleep 12
mark "cpu_0.8"        ; resize 800m 1Gi           ; sleep 12

# Memory part: no CPU load, only the garbage.
mark "switch_to_memory"; app cpu=0                ; resize 1 1Gi; app "live=300&rate=200"; sleep 3
mark "mem_start"                                  ; sleep 15
mark "knob_450"       ; memlimit 450              ; sleep 15
mark "resize_up"      ; resize 4 2Gi              ; sleep 15
mark "knob_1800"      ; memlimit 1800             ; sleep 20
mark "gogc_off"       ; app gogc=off              ; sleep 20

mark "pod_first"      ; resize 1 1Gi              ; sleep 20
blocked=$(kubectl get pod "$pod" -o jsonpath='{.status.conditions[?(@.type=="PodResizeInProgress")].message}')
echo "resize status: ${blocked:-none}"
mark "pod_first_knob_900"; memlimit 900           ; wait_limit 1024
mark "pod_first_applied"                          ; sleep 12

mark "grow_again"     ; resize 4 2Gi              ; wait_limit 2048; memlimit 1800; sleep 20
mark "knob_first"     ; memlimit 900              ; wait_used_below 1024
mark "knob_first_resize"; resize 1 1Gi            ; wait_limit 1024
mark "knob_first_applied"                         ; sleep 12

mark "knob_too_low"   ; memlimit 200              ; sleep 15
mark "knob_900_again" ; memlimit 900              ; sleep 12
mark "knob_too_high"  ; memlimit 1800
kubectl wait --for=jsonpath='{.status.phase}'=Failed "pod/$pod" --timeout=60s
mark "end"

kubectl logs "$pod" -c go > "$out/app.log"
sed -n 's/^row,//p' "$out/app.log" > "$out/app.csv"
{ echo "time_ms,what,old,new"; sed -n 's/^change,//p' "$out/app.log"; } > "$out/changes.csv"
rm "$out/app.log"
uid=$(kubectl get pod "$pod" -o jsonpath='{.metadata.uid}')
kubectl get events --field-selector "involvedObject.uid=$uid" --sort-by=.lastTimestamp \
  -o custom-columns=TIME:.lastTimestamp,REASON:.reason,MESSAGE:.message > "$out/pod_events.txt"
read -r end_cid restarts exit_code reason < <(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].containerID} {.status.containerStatuses[0].restartCount} {.status.containerStatuses[0].state.terminated.exitCode} {.status.containerStatuses[0].state.terminated.reason}{"\n"}')
echo "pod after the limit was set too high: $reason, exit code $exit_code"

step "Checks"
python3 "$here/summarize.py" "$out" "$blocked" \
  "$([ "$cid" = "$end_cid" ] && echo same || echo changed)" "$restarts" "$exit_code" "$reason"
