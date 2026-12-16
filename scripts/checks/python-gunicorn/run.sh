#!/usr/bin/env bash
# Phase 2 check (docs/CHECKLIST.md): can Gunicorn workers be added and removed while the pod runs (TTIN / TTOU), does
# that work together with an in-place resize, and in which order is it safe?
# Run WITHOUT sudo:  bash scripts/checks/python-gunicorn/run.sh
#
# Takes about 5 minutes and needs internet (the pod installs Gunicorn from PyPI when it starts).
# Writes experiments/results/<date>_python-gunicorn-workers/ and deletes the pod at the end.
# Ends with a PASS/FAIL line per check; the exit code is 0 only if all pass.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../cluster/lib.sh"
need_user

here=$REPO_DIR/scripts/checks/python-gunicorn
pod=python-gunicorn
MIB=1048576
out=${1:-$REPO_DIR/experiments/results/$(date +%F)_python-gunicorn-workers}
[ ! -e "$out" ] || die "$out already exists; pass another folder name"
mkdir -p "$out"
exec > >(tee "$out/run.log") 2>&1

cleanup() {
  [ -z "${load:-}" ] || kill "$load" 2>/dev/null || true
  kubectl delete pod "$pod" --ignore-not-found --wait=true > /dev/null
  kubectl delete configmap python-gunicorn-src --ignore-not-found > /dev/null
}
trap cleanup EXIT

mark() { echo "$(date +%s),$1" >> "$out/events.csv"; step "$(date +%T) $1"; }   # mark <what just started>
# The slim image has no kill program, only the one built into its shell.
send() { kubectl exec "$pod" -- sh -c "$1"; }
count() { wc -w < "/proc/$main/task/$main/children"; }                          # workers = children of the main process
workers() {  # workers <n>: one signal at a time, waiting for each to take effect, because quick repeats get lost
  local before sig
  while before=$(count); [ "$before" != "$1" ]; do
    [ "$before" -lt "$1" ] && sig=TTIN || sig=TTOU
    send "kill -$sig 1"
    for _ in $(seq 100); do [ "$(count)" = "$before" ] || break; sleep 0.1; done
    [ "$(count)" != "$before" ] || die "no change 10 s after $sig"
  done
  echo "workers: $1"
}
resize() {  # resize <cpu> <memory>
  kubectl patch pod "$pod" --subresource resize --patch \
    "{\"spec\":{\"containers\":[{\"name\":\"python\",\"resources\":{\"requests\":{\"cpu\":\"$1\",\"memory\":\"$2\"},\"limits\":{\"cpu\":\"$1\",\"memory\":\"$2\"}}}]}}"
}
wait_limit() {  # wait_limit <MiB>: until the container's memory limit has changed
  for _ in $(seq 900); do [ "$(cat "$cg/memory.max")" = $(($1 * MIB)) ] && return; sleep 0.1; done
  die "memory limit did not become $1 MiB in 90 s"
}

cleanup
echo "time,event" > "$out/events.csv"
kubectl create configmap python-gunicorn-src --from-file="$here/worker_probe.py"
kubectl apply -f "$here/pod.yaml"
kubectl wait --for=condition=Ready "pod/$pod" --timeout=300s
url=http://$(kubectl get pod "$pod" -o jsonpath='{.status.podIP}'):8000
curl -sf --retry 60 --retry-delay 1 --retry-all-errors -o /dev/null "$url/info"
cid=$(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].containerID}')
cg=$(find /sys/fs/cgroup/kubepods.slice -type d -name "cri-containerd-${cid#containerd://}.scope")
[ -n "$cg" ] || die "container cgroup not found"
main=$(while read -r p; do awk -v p="$p" '/^NSpid/ && $NF == 1 {print p}' "/proc/$p/status"; done < "$cg/cgroup.procs")
[ -n "$main" ] || die "Gunicorn's main process not found"

{
  echo "- Commit: $(git -C "$REPO_DIR" describe --always --dirty --abbrev=12)"
  echo "- Who / where: laptop"
  echo "- Runtime + app: python, worker_probe (each worker holds 250 MiB, requests are pure CPU work); a check, not one of the study's test apps"
  echo "- Versions: $(send 'python --version'), $(send 'gunicorn --version')"
  echo "- Gunicorn command: $(tr '\0' ' ' < "/proc/$main/cmdline")"
  echo "- Resize: 1 CPU / 1Gi to 2 CPU / 2Gi and back, twice, in place"
  echo "- Load: load_and_sample.py on the laptop, 8 clients that each wait for an answer before the next request"
  echo "- Knob setting / policy: worker count changed by hand-written steps with TTIN / TTOU, see events.csv"
  echo "- Notes: one run, to check the mechanism; not a performance measurement. Times are Unix seconds."
} > "$out/meta.md"
curl -sf "$url/info" > "$out/info_start.json"

python3 "$here/load_and_sample.py" "$url/" "$cg" "$main" > "$out/samples.csv" 2> "$out/load_errors.log" & load=$!
sleep 3

mark "start"                                        ; sleep 15
mark "workers_3"          ; workers 3               ; sleep 12
mark "workers_1"          ; workers 1               ; sleep 10
mark "ttou_at_1"          ; send "kill -TTOU 1"     ; sleep 8
mark "resize_up"          ; resize 2 2Gi            ; sleep 15
curl -sf "$url/info" > "$out/info_resized.json"
mark "workers_2"          ; workers 2               ; sleep 12
mark "burst"              ; send "kill -TTIN 1; kill -TTIN 1; kill -TTIN 1"; sleep 8
burst=$(($(count) - 2))   ; echo "3 TTIN at once added $burst worker(s)"
mark "workers_5"          ; workers 5               ; sleep 20

mark "pod_first"          ; resize 1 1Gi            ; sleep 20
blocked=$(kubectl get pod "$pod" -o jsonpath='{.status.conditions[?(@.type=="PodResizeInProgress")].message}')
echo "resize status: ${blocked:-none}"
mark "pod_first_workers_1"; workers 1
mark "pod_first_waiting"  ; wait_limit 1024
mark "pod_first_applied"  ; sleep 10

mark "grow_again"         ; resize 2 2Gi            ; wait_limit 2048; workers 5; sleep 20
mark "workers_first"      ; workers 1
mark "workers_first_resize"; resize 1 1Gi           ; wait_limit 1024
mark "workers_first_applied"; sleep 10

mark "workers_3_at_1Gi"   ; workers 3               ; sleep 10
mark "one_too_many"       ; send "kill -TTIN 1"
kubectl wait --for=jsonpath='{.status.phase}'=Failed "pod/$pod" --timeout=60s
mark "end"
kubectl logs "$pod" > "$out/gunicorn.log"
uid=$(kubectl get pod "$pod" -o jsonpath='{.metadata.uid}')   # by id: the name would also match pods of earlier runs
kubectl get events --field-selector "involvedObject.uid=$uid" --sort-by=.lastTimestamp \
  -o custom-columns=TIME:.lastTimestamp,REASON:.reason,MESSAGE:.message > "$out/pod_events.txt"
read -r end_cid restarts exit_code reason < <(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].containerID} {.status.containerStatuses[0].restartCount} {.status.containerStatuses[0].state.terminated.exitCode} {.status.containerStatuses[0].state.terminated.reason}{"\n"}')
echo "pod after one worker too many: $reason, exit code $exit_code"

step "Checks"
python3 "$here/summarize.py" "$out" "$burst" "$blocked" \
  "$([ "$cid" = "$end_cid" ] && echo same || echo changed)" "$restarts" "$exit_code" "$reason"
