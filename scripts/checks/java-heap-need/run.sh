#!/usr/bin/env bash
# Which formula tells how much heap a Java app needs? Its answers become the labels the ML learns from (docs/CHECKLIST.md, "Define peak heap need").
# Run WITHOUT sudo:  bash scripts/checks/java-heap-need/run.sh [FOLDER]
# First set the speed limit for measured runs (D-018, docs/SETUP.md), close other apps and leave the laptop alone.
#
# Four versions of one small app at 600 requests per second, each with one thing changed. For every version the heap limit is set live to seven values.
# This finds the real sweet spot: the smallest limit that is as fast as the largest one. summarize.py then checks which formula finds the same
# without looking at latency. Two rounds with new pods, the second in the opposite order. Takes about 95 minutes.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../cluster/lib.sh"
need_user

here=$REPO_DIR/scripts/checks/java-heap-need
app=$REPO_DIR/scripts/checks/java-knob-load/App.java
pod=java-need
out=${1:-$REPO_DIR/experiments/results/$(date +%F)_java-heap-need}
# For a quick try of the scripts: SETTLE=5 MEASURE=8 WARMUP=5 ANY_SPEED=1 VERSIONS=base bash run.sh /tmp/try
settle=${SETTLE:-25} measure=${MEASURE:-60} warmup=${WARMUP:-60} rate=600
read -ra versions <<< "${VERSIONS:-base more-data more-garbage fewer-cpus}"
declare -A cpus=([base]=2 [more-data]=2 [more-garbage]=2 [fewer-cpus]=1.5 [data-450]=2 [garbage-1.5]=2 [data-450-cpus-1.5]=1.5
                 [data-375]=2 [garbage-1.75]=2 [cpus-1.75]=1.75 [mixed]=1.75)
# cache MiB, garbage KiB per request, how often each request reads its garbage. Chosen in a short try at speed 65 (LOG.md) so that the pod is
# about as busy in every version (66 to 71% of its CPUs at 1536 MiB): 4 reads of twice the garbage cost about as much as 8 of the normal amount, and
# with the normal 8 reads 1.5 CPUs were overloaded at every heap size (p99 65 ms at 1536 MiB), so "fewer-cpus" does 6.
declare -A args=([base]="300 1024 8" [more-data]="600 1024 8" [more-garbage]="300 2048 4" [fewer-cpus]="300 1024 6"
                 [data-450]="450 1024 8" [garbage-1.5]="300 1536 5" [data-450-cpus-1.5]="450 1024 4"
                 [data-375]="375 1024 8" [garbage-1.75]="300 1792 4" [cpus-1.75]="300 1024 7" [mixed]="400 1280 6")
# heap limits in MiB, in the order of round 1
declare -A limits=([base]="704 512 896 640 1536 576 768" [more-data]="960 768 1216 896 1536 832 1088"
                   [more-garbage]="768 512 1088 704 1536 640 896" [fewer-cpus]="704 512 1024 640 1536 896 768"
                   [data-450]="1024 640 1280 768 1536 896 1152" [garbage-1.5]="768 512 1088 640 1536 704 896"
                   [data-450-cpus-1.5]="896 640 1280 1024 1536 768 1152"
                   [data-375]="704 512 1024 640 1536 576 832" [garbage-1.75]="768 512 1088 640 1536 704 896"
                   [cpus-1.75]="704 512 896 640 1536 576 768" [mixed]="1024 640 1280 768 1536 896 1152")
reverse() { printf '%s\n' "$@" | tac | paste -sd ' '; }
speed() { cat /sys/devices/system/cpu/intel_pstate/max_perf_pct; }
speed_ok() { [ -n "${ANY_SPEED:-}" ] || [ "$(speed)" = 65 ]; }
[ ! -e "$out" ] || die "$out already exists; pass another folder name"
speed_ok || die "the processor speed limit is $(speed), not 65 (docs/SETUP.md)"
mkdir -p "$out"
exec > >(tee "$out/run.log") 2>&1

stop_pod() {
  for p in ${samplers:-}; do kill "$p" && wait "$p"; done 2> /dev/null || true
  samplers=
  kubectl delete pod "$pod" --ignore-not-found --wait=true > /dev/null
}
trap 'stop_pod; kubectl delete configmap java-need-src --ignore-not-found > /dev/null' EXIT
stop_pod
kubectl delete configmap java-need-src --ignore-not-found > /dev/null
kubectl create configmap java-need-src --from-file="$app"

set_knob() {  # set_knob <MiB>: plain bytes, and read it back, because jcmd doesn't complain about a wrong value
  kubectl exec "$pod" -- jcmd 1 VM.set_flag SoftMaxHeapSize $(($1 * 1048576)) > /dev/null
  [ "$(kubectl exec "$pod" -- jcmd 1 VM.flags -all | awk '$2 == "SoftMaxHeapSize" {print $4}')" = $(($1 * 1048576)) ] || die "SoftMaxHeapSize was not set"
}

{
  echo "- Commit: $(git -C "$REPO_DIR" describe --always --dirty --abbrev=12)"
  echo "- Who / where: laptop"
  echo "- Runtime + app: java, scripts/checks/java-knob-load/App.java; not one of the study's test apps"
  for v in "${versions[@]}"; do echo "- Version $v: ${cpus[$v]} CPUs / 2Gi, App ${args[$v]} (cache MiB, garbage KiB per request, read passes), limits ${limits[$v]} MiB"; done
  echo "- Resize: none"
  echo "- Load: $(~/.local/bin/wrk2 -v 2>&1 | grep -o 'wrk [0-9][^ ]*'), $rate requests/s, 50 connections; $settle s to settle and $measure s measured at every limit"
  echo "- Clock: governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor), power profile $(powerprofilesctl get), max_perf_pct $(speed)"
  echo "- Notes: times are Unix seconds. windows.csv lists the measured time of every step. Round 2 runs versions and limits in the opposite order."
} > "$out/meta.md"

echo "version,round,cpus,limit_mib,start,end" > "$out/windows.csv"
for r in 1 2; do
  [ $r = 1 ] && order="${versions[*]}" || order=$(reverse "${versions[@]}")
  for v in $order; do
    [ $r = 1 ] && steps=${limits[$v]} || steps=$(reverse ${limits[$v]})
    step "$(date +%T) Round $r of 2, version $v: $steps"
    sed -e "s/@CPUS@/${cpus[$v]}/" -e "s/@APP@/${args[$v]}/" "$here/pod.yaml" | kubectl apply -f -
    kubectl wait --for=condition=Ready "pod/$pod" --timeout=300s > /dev/null
    url=http://$(kubectl get pod "$pod" -o jsonpath='{.status.podIP}'):8080/
    curl -sf --retry 30 --retry-delay 1 --retry-all-errors "$url" > /dev/null
    name=$out/${v}_round$r
    python3 "$REPO_DIR/scripts/monitoring/cgroup_sampler.py" --pod "$pod" --out "${name}_cgroup.csv" & samplers=$!
    python3 "$REPO_DIR/scripts/monitoring/gc_cpu.py" "$pod" "${name}_gc_cpu.csv" & samplers+=" $!"
    bash "$REPO_DIR/scripts/loadgen/load.sh" "$url" $rate "$warmup" 50 "${name}_warmup"
    rm "${name}_warmup"*
    for limit in $steps; do
      echo "$(date +%T) heap limit $limit MiB"
      set_knob "$limit"
      start=$(date +%s)
      bash "$REPO_DIR/scripts/loadgen/load.sh" "$url" $rate $((settle + measure + 2)) 50 "${name}_$limit"
      echo "$v,$r,${cpus[$v]},$limit,$((start + settle)),$((start + settle + measure))" >> "$out/windows.csv"
      speed_ok || die "the processor speed limit changed during the test"
    done
    state=$(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].restartCount} {.status.phase}')
    [ "$state" = "0 Running" ] || die "the pod did not survive: $state"
    kubectl logs "$pod" > "${name}_app.csv"
    kubectl exec "$pod" -- cat /tmp/gc.log | gzip > "${name}_gc.log.gz"
    stop_pod
  done
done

step "Result"
python3 "$here/${SUMMARY:-summarize.py}" "$out"
