#!/usr/bin/env bash
# Phase 2 check (docs/CHECKLIST.md): can we trust wrk2, our load generator (D-017)?
#   1. Rate:    does the server really get the number of requests per second we ask for, evenly spread?
#   2. Latency: when the server freezes for 1 second, does wrk2 report the latency that follows from simple arithmetic?
#   3. CPU:     does a busy pod get less done while wrk2 runs next to it?
# Needs wrk2 (scripts/loadgen/build.sh).  Run WITHOUT sudo:  bash scripts/checks/loadgen/run.sh [FOLDER] [PARTS]
# PARTS is any of "rate freeze cpu" (default: all). Close other apps first.
#
# Takes about 15 minutes. Writes experiments/results/<date>_loadgen-wrk2/ and deletes the test pods at the end.
# Ends with a PASS/FAIL line per check; the exit code is 0 only if all pass.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../cluster/lib.sh"
need_user

here=$REPO_DIR/scripts/checks/loadgen
busy_src=$REPO_DIR/scripts/checks/go-runtime          # the program of the Go check: keeps CPUs busy and counts its work
load() { bash "$REPO_DIR/scripts/loadgen/load.sh" "$@"; }
out=${1:-$REPO_DIR/experiments/results/$(date +%F)_loadgen-wrk2}
parts=${2:-rate freeze cpu}
[ ! -e "$out" ] || die "$out already exists; pass another folder name"
[ -x ~/.local/bin/wrk2 ] && [ -x ~/.local/bin/wrk2-official ] || die "run scripts/loadgen/build.sh first"
mkdir -p "$out"
exec > >(tee "$out/run.log") 2>&1

cleanup() {
  kubectl delete pod loadgen-target go-runtime --ignore-not-found --wait=true > /dev/null
  kubectl delete configmap loadgen-target-src go-runtime-src --ignore-not-found > /dev/null
}
trap cleanup EXIT
cleanup

step "Start the test server (2 CPUs)"
kubectl create configmap loadgen-target-src --from-file="$here/main.go" --from-file="$here/go.mod"
kubectl apply -f "$here/pod.yaml"
kubectl wait --for=condition=Ready pod/loadgen-target --timeout=300s
url=http://$(kubectl get pod loadgen-target -o jsonpath='{.status.podIP}'):8080
curl -sf --retry 30 --retry-delay 1 --retry-all-errors "$url/stats"
arrivals() { curl -sf "$url/arrivals"; }              # the server's own list of arrival times; asking empties it

pstate=/sys/devices/system/cpu/intel_pstate
clock() { paste -sd' ' $pstate/max_perf_pct $pstate/no_turbo; }
clock_at_start=$(clock)
{
  echo "- Commit: $(git -C "$REPO_DIR" describe --always --dirty --abbrev=12)"
  echo "- Who / where: laptop"
  echo "- Runtime + app: none of the study's apps; a tiny Go web server (scripts/checks/loadgen/main.go) and a busy Go pod (scripts/checks/go-runtime/main.go)"
  echo "- Load: $(~/.local/bin/wrk2 -v 2>&1 | grep -o 'wrk [0-9][^ ]*'), sha256 $(sha256sum ~/.local/bin/wrk2 | cut -c1-16), 1 thread on CPUs 16-19; parts run: $parts"
  echo "- Resize: none"
  echo "- Clock: governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor), max_perf_pct $(cat $pstate/max_perf_pct), no_turbo $(cat $pstate/no_turbo), power profile $(powerprofilesctl get)"
  echo "- Knob setting / policy: none"
  echo "- Notes: checks the load generator, not a runtime. Times are Unix seconds, or microseconds where the column says so."
} > "$out/meta.md"

if [[ $parts == *rate* ]]; then
  for rate in 100 500 1000 2000 5000; do
    connections=$(( rate < 500 ? 10 : 50 ))
    step "$(date +%T) Rate: $rate requests per second for 40 s, $connections connections"
    arrivals > /dev/null
    load "$url/" "$rate" 40 "$connections" "$out/rate_$rate"
    arrivals | gzip > "$out/rate_${rate}_arrivals.txt.gz"
    sleep 2
  done
  for rate in 100 1000; do
    step "$(date +%T) The same with the official wrk2: $rate requests per second"
    arrivals > /dev/null
    taskset -c 16-19 ~/.local/bin/wrk2-official -t1 -c$(( rate < 500 ? 10 : 50 )) -d40s -R$rate -U "$url/" > "$out/official_$rate.txt"
    arrivals | gzip > "$out/official_${rate}_arrivals.txt.gz"
    sleep 2
  done
fi

if [[ $parts == *freeze* ]]; then
  for run in 1 2 3; do
    step "$(date +%T) Freeze $run of 3: 1000 requests per second for 40 s, the server freezes for 1 s after 25 s"
    load "$url/" 1000 40 50 "$out/freeze_$run" &
    sleep 25
    curl -sf "$url/freeze?ms=1000" | tee "$out/freeze_$run.csv"
    wait $!
    sleep 2
  done
fi

if [[ $parts == *cpu* ]]; then
  step "$(date +%T) CPU: a pod that keeps 4 CPUs busy, with and without 1000 requests per second to the other pod"
  kubectl create configmap go-runtime-src --from-file="$busy_src/main.go" --from-file="$busy_src/go.mod"
  sed 's/cpu: "1", memory: 1Gi/cpu: "4", memory: 1Gi/' "$busy_src/pod.yaml" | kubectl apply -f -
  kubectl wait --for=condition=Ready pod/go-runtime --timeout=300s
  curl -sf --retry 30 --retry-delay 1 --retry-all-errors "http://$(kubectl get pod go-runtime -o jsonpath='{.status.podIP}'):8080/set?cpu=4"
  sleep 10
  python3 "$here/busy_pod.py" "$out/busy_pod.csv" "$url/" 1000 50 15 6
fi

[ "$(clock)" = "$clock_at_start" ] || die "the processor speed limit was changed during the run, so the results can't be used"
step "Checks"
python3 "$here/summarize.py" "$out"
