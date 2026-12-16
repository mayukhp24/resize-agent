#!/usr/bin/env bash
# Which processor speed limit keeps a busy pod's speed steady, whatever else runs? (docs/CHECKLIST.md phase 3, D-018)
#   bash scripts/checks/cpu-speed/run.sh [FOLDER] ["85 80 75 70 65 60"]
# Run this WITHOUT sudo, then start  sudo bash scripts/cluster/07-speed-limit-test.sh  in another terminal: it sets the limits.
#
# For every value, about 10 minutes: a pod that keeps 4 CPUs busy runs alone, next to wrk2, next to wrk2 and 8 more busy CPUs for
# 6 minutes (worst case for heat and power), and then next to wrk2 and alone once more. SHORT=1 takes 2 minutes per value instead:
# use it first on all values, then do the long test on the highest ones that pass. KEEP_SUDO=1 leaves the sudo script running for that.
# Writes experiments/results/<date>_cpu-speed-limit/ and deletes the test pods at the end.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../cluster/lib.sh"
need_user

here=$REPO_DIR/scripts/checks/cpu-speed
busy_src=$REPO_DIR/scripts/checks/go-runtime           # keeps CPUs busy and counts its work
server_src=$REPO_DIR/scripts/checks/loadgen            # the tiny web server that gets the requests
out=${1:-$REPO_DIR/experiments/results/$(date +%F)_cpu-speed-limit}
values=${2:-85 80 75 70 65 60}
[ ! -e "$out" ] || die "$out already exists; pass another folder name"
[ -x ~/.local/bin/wrk2 ] || die "run scripts/loadgen/build.sh first"
mkdir -p "$out"
exec > >(tee "$out/run.log") 2>&1

ctl=~/resize-agent-logs/cluster
cleanup() {
  [ -n "${KEEP_SUDO:-}" ] || [ ! -e "$ctl/speed-limit.running" ] || echo "done" > "$ctl/speed-limit.request"
  kubectl delete pod busy neighbour loadgen-target --ignore-not-found --wait=true > /dev/null
  kubectl delete configmap go-runtime-src loadgen-target-src --ignore-not-found > /dev/null
}
trap cleanup EXIT
kubectl delete pod busy neighbour loadgen-target --ignore-not-found --wait=true > /dev/null
kubectl delete configmap go-runtime-src loadgen-target-src --ignore-not-found > /dev/null

step "Start the pods. Each is held on its own cores, so that only speed and heat can make a difference"
kubectl create configmap go-runtime-src --from-file="$busy_src/main.go" --from-file="$busy_src/go.mod"
kubectl create configmap loadgen-target-src --from-file="$server_src/main.go" --from-file="$server_src/go.mod"
# pod <file> <old name> <new name> <program> <CPU limit> <cores>
pod() {
  sed -e "s/name: $2\$/name: $3/; s/app: $2\$/app: $3/" -e "s#command: \[$4\]#command: [taskset, -c, \"$6\", $4]#" \
      -e "s/cpu: \"[0-9]*\", memory: 1Gi/cpu: \"$5\", memory: 1Gi/" "$1" | kubectl apply -f -
}
pod "$busy_src/pod.yaml"   go-runtime     busy           /app/probe  4 0,2,4,6                  # 4 performance cores
pod "$busy_src/pod.yaml"   go-runtime     neighbour      /app/probe  8 8,10,12,14,20,21,22,23   # the other 4, and 4 efficiency cores
pod "$server_src/pod.yaml" loadgen-target loadgen-target /app/server 2 16-19                    # with wrk2
kubectl wait --for=condition=Ready pod/busy pod/neighbour pod/loadgen-target --timeout=300s
ip() { kubectl get pod "$1" -o jsonpath='{.status.podIP}'; }
for p in busy neighbour; do curl -sf --retry 30 --retry-delay 1 --retry-all-errors "http://$(ip $p):8080/set?cpu=0"; done

{
  echo "- Commit: $(git -C "$REPO_DIR" describe --always --dirty --abbrev=12)"
  echo "- Who / where: laptop"
  echo "- Runtime + app: none of the study's apps; busy Go pods (scripts/checks/go-runtime/main.go)"
  echo "- Load: $(~/.local/bin/wrk2 -v 2>&1 | grep -o 'wrk [0-9][^ ]*'), 1000 requests/s, 50 connections, to a tiny Go web server"
  echo "- Resize: none"
  echo "- Clock: governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor), power profile $(powerprofilesctl get), max_perf_pct tested: $values"
  echo "- Knob setting / policy: none"
  echo "- Notes: chooses a testbed setting. Times are Unix seconds. Room temperature not measured."
} > "$out/meta.md"

if [ "$values" != "$(cat /sys/devices/system/cpu/intel_pstate/max_perf_pct)" ]; then
  step "$(date +%T) Waiting (up to 60 min) for: sudo bash scripts/cluster/07-speed-limit-test.sh"
  for _ in $(seq 3600); do [ ! -e "$ctl/speed-limit.running" ] || break; sleep 1; done
  [ -e "$ctl/speed-limit.running" ] || die "the sudo script was not started"
fi

step "$(date +%T) Measure"
python3 "$here/measure.py" "$out" "$ctl/speed-limit.request" "http://$(ip busy):8080" "http://$(ip neighbour):8080" "http://$(ip loadgen-target):8080/" $values

step "Result"
python3 "$here/summarize.py" "$out"
