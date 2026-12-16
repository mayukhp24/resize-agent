#!/usr/bin/env bash
# Phase 2 check (docs/CHECKLIST.md): can SoftMaxHeapSize be changed while Java runs in a pod, does ZGC obey it, and
# does it work together with an in-place resize?  Run WITHOUT sudo:  bash scripts/checks/java-softmax/run.sh
#
# Takes about 3 minutes. Writes experiments/results/<date>_java-softmax-knob/ and deletes the pod at the end.
# Ends with a PASS/FAIL line per check; the exit code is 0 only if all pass.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../cluster/lib.sh"
need_user

here=$REPO_DIR/scripts/checks/java-softmax
pod=java-softmax
MIB=1048576
out=${1:-$REPO_DIR/experiments/results/$(date +%F)_java-softmax-knob}
[ ! -e "$out" ] || die "$out already exists; pass another folder name"
mkdir -p "$out"
exec > >(tee "$out/run.log") 2>&1

cleanup() {
  [ -z "${sampler:-}" ] || kill "$sampler" 2>/dev/null || true
  kubectl delete pod "$pod" --ignore-not-found --wait=true > /dev/null
  kubectl delete configmap java-softmax-src --ignore-not-found > /dev/null
}
trap cleanup EXIT

mark() { echo "$(date +%s),$1" >> "$out/events.csv"; step "$(date +%T) $1"; }   # mark <what just started>
jcmd_flag() { kubectl exec "$pod" -- jcmd 1 VM.set_flag SoftMaxHeapSize "$1"; }
read_flag() { kubectl exec "$pod" -- jcmd 1 VM.flags -all | awk '$2 == "SoftMaxHeapSize" {print $4}'; }
resize() {  # resize <cpu> <memory>
  kubectl patch pod "$pod" --subresource resize --patch \
    "{\"spec\":{\"containers\":[{\"name\":\"java\",\"resources\":{\"requests\":{\"cpu\":\"$1\",\"memory\":\"$2\"},\"limits\":{\"cpu\":\"$1\",\"memory\":\"$2\"}}}]}}"
}

# One row per second, read from the host so it adds no load inside the pod.
sample_cgroup() {  # sample_cgroup <container cgroup folder>
  echo "time,cpu_max,memory_max_mib,memory_current_mib,anon_mib,shmem_mib,oom_kill"
  while sleep 1; do
    awk -v t="$(date +%s)" -v m=$MIB '
      FILENAME ~ /cpu.max$/        {cpu = $1 "/" $2}
      FILENAME ~ /memory.max$/     {max = $1 / m}
      FILENAME ~ /memory.current$/ {cur = $1 / m}
      $1 == "anon" {anon = $2 / m}  $1 == "shmem" {shmem = $2 / m}  $1 == "oom_kill" {oom = $2}
      END {printf "%d,%s,%d,%d,%d,%d,%d\n", t, cpu, max, cur, anon, shmem, oom}' \
      "$1"/cpu.max "$1"/memory.max "$1"/memory.current "$1"/memory.stat "$1"/memory.events
  done
}

cleanup
echo "time,event" > "$out/events.csv"
kubectl create configmap java-softmax-src --from-file="$here/HeapProbe.java"
kubectl apply -f "$here/pod.yaml"
kubectl wait --for=condition=Ready "pod/$pod" --timeout=300s
cid=$(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].containerID}')
cg=$(find /sys/fs/cgroup/kubepods.slice -type d -name "cri-containerd-${cid#containerd://}.scope")
[ -n "$cg" ] || die "container cgroup not found"
sample_cgroup "$cg" > "$out/cgroup.csv" & sampler=$!
sleep 10   # compile, start, first collections

{
  echo "- Commit: $(git -C "$REPO_DIR" describe --always --dirty --abbrev=12)"
  echo "- Who / where: laptop"
  echo "- Runtime + app: java, HeapProbe (64 MiB live, 200 MiB/s garbage); a check, not one of the study's test apps"
  echo "- JVM: $(kubectl exec "$pod" -- jcmd 1 VM.version | tail -n +2 | paste -sd ' ')"
  echo "- JVM command: $(kubectl exec "$pod" -- jcmd 1 VM.command_line | grep '^jvm_args')"
  echo "- Resize: 1 CPU / 1Gi to 2 CPU / 2Gi and back, in place"
  echo "- Load: built into HeapProbe"
  echo "- Knob setting / policy: SoftMaxHeapSize set by hand-written steps, see events.csv"
  echo "- Notes: one run, to check the mechanism; not a performance measurement. probe.csv times are UTC, the others Unix seconds."
} > "$out/meta.md"

mark "start_512"                                  ; sleep 20
mark "knob_256"   ; jcmd_flag $((256 * MIB))      ; sleep 30
mark "bad_values"
jcmd_flag 384m    ; suffix_value=$(read_flag)     ; echo "after '384m' the flag is: $suffix_value"
above=$(jcmd_flag $((3072 * MIB)))                ; echo "$above"
mark "knob_512"   ; jcmd_flag $((512 * MIB))      ; sleep 15
mark "resize_up"  ; resize 2 2Gi                  ; sleep 25
mark "knob_1536"  ; jcmd_flag $((1536 * MIB))     ; sleep 30
mark "resize_down"; resize 1 1Gi                  ; sleep 15
blocked=$(kubectl get pod "$pod" -o jsonpath='{.status.conditions[?(@.type=="PodResizeInProgress")].message}')
echo "resize status: ${blocked:-none}"
mark "knob_512_again"; jcmd_flag $((512 * MIB))
for _ in $(seq 1 90); do [ "$(cat "$cg/memory.max")" = $((1024 * MIB)) ] && break; sleep 1; done
mark "limit_1024" ; sleep 30
mark "end"

kubectl logs "$pod" > "$out/probe.csv"
kubectl cp "$pod:/tmp/gc.log" "$out/gc.log" > /dev/null
end_cid=$(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].containerID}')
restarts=$(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].restartCount}')
kill "$sampler"; sampler=

step "Checks"
python3 "$here/summarize.py" "$out" "$suffix_value" "$above" "$blocked" \
  "$([ "$cid" = "$end_cid" ] && echo same || echo changed)" "$restarts"
