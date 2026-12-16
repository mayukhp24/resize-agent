#!/usr/bin/env bash
# Phase 2 check (docs/CHECKLIST.md): does the monitoring stack really deliver one fresh, correct sample per second?
# Compares what Prometheus stored with the kernel's own cgroup files, over 10 minutes of a busy pod with resizes.
# Needs the stack running (kubectl apply -k manifests/monitoring).  Run WITHOUT sudo:  bash scripts/checks/monitoring/run.sh
#
# Takes about 13 minutes. Writes experiments/results/<date>_monitoring-accuracy/ and deletes the test pod at the end.
# Ends with a PASS/FAIL line per check; the exit code is 0 only if all pass.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../cluster/lib.sh"
need_user

here=$REPO_DIR/scripts/checks/monitoring
app_src=$REPO_DIR/scripts/checks/go-runtime      # the load program of the Go check: its CPU and memory use can be set
sampler=$REPO_DIR/scripts/monitoring/cgroup_sampler.py
pod=go-runtime
out=${1:-$REPO_DIR/experiments/results/$(date +%F)_monitoring-accuracy}
[ ! -e "$out" ] || die "$out already exists; pass another folder name"
for d in ds/cadvisor ds/node-exporter deploy/prometheus; do
  kubectl rollout status -n monitoring "$d" --timeout=60s > /dev/null || die "monitoring is not running: $d"
done
mkdir -p "$out"
exec > >(tee "$out/run.log") 2>&1

samplers=()
cleanup() {
  [ ${#samplers[@]} -eq 0 ] || kill "${samplers[@]}" 2>/dev/null || true
  kubectl delete pod "$pod" --ignore-not-found --wait=true > /dev/null
  kubectl delete configmap go-runtime-src --ignore-not-found > /dev/null
}
trap cleanup EXIT

mark() { echo "$(date +%s.%3N),$1" >> "$out/events.csv"; step "$(date +%T) $1"; }   # mark <what just started>
app() { curl -sf "$url/set?$1"; }                                                   # app <setting=value>, see main.go
resize() {  # resize <cpu> <memory>
  kubectl patch pod "$pod" --subresource resize --patch \
    "{\"spec\":{\"containers\":[{\"name\":\"go\",\"resources\":{\"requests\":{\"cpu\":\"$1\",\"memory\":\"$2\"},\"limits\":{\"cpu\":\"$1\",\"memory\":\"$2\"}}}]}}"
}

cleanup
echo "time,event" > "$out/events.csv"
kubectl create configmap go-runtime-src --from-file="$app_src/main.go" --from-file="$app_src/go.mod"
kubectl apply -f "$app_src/pod.yaml"
kubectl wait --for=condition=Ready "pod/$pod" --timeout=300s
url=http://$(kubectl get pod "$pod" -o jsonpath='{.status.podIP}'):8080
curl -sf --retry 30 --retry-delay 1 --retry-all-errors "$url/set"

# The reference: the kernel's numbers for the test pod. And the cost of each monitoring pod, measured the same way.
python3 "$sampler" --pod "$pod" --out "$out/cgroup.csv" & samplers+=($!)
for name in cadvisor node-exporter prometheus grafana; do
  p=$(kubectl get pod -n monitoring -l "app=$name" -o jsonpath='{.items[*].metadata.name}')
  [ -z "$p" ] || { python3 "$sampler" --namespace monitoring --pod "$p" --out "$out/cost_$name.csv" & samplers+=($!); }
done

{
  echo "- Commit: $(git -C "$REPO_DIR" describe --always --dirty --abbrev=12)"
  echo "- Who / where: laptop"
  echo "- Runtime + app: go, scripts/checks/go-runtime/main.go, used only to make CPU and memory load; not one of the study's test apps"
  echo "- Monitoring: $(grep -rhoP 'image: \K[^@]+' "$REPO_DIR"/manifests/monitoring | sort -u | paste -sd' ')"
  echo "- Resize, in place: 1 CPU / 1Gi to 2 CPU / 2Gi and back, twice"
  echo "- Load: built into the app, changed by hand-written steps, see events.csv"
  echo "- Knob setting / policy: none"
  echo "- Notes: checks the measuring tools, not a runtime. Times are Unix seconds."
} > "$out/meta.md"

step "Asking the kubelet's built-in cAdvisor once a second for 60 s, for comparison"
echo "asked,read" > "$out/kubelet_cadvisor.csv"
for _ in $(seq 60); do
  asked=$(date +%s.%3N)
  kubectl get --raw /api/v1/nodes/omen/proxy/metrics/cadvisor \
    | awk -v a="$asked" '/^container_memory_usage_bytes\{container="etcd"/ {printf "%s,%.3f\n", a, $NF / 1000}' >> "$out/kubelet_cadvisor.csv"
  sleep 0.9
done

start=$(date +%s)
mark "idle"                                                       ; sleep 60
mark "cpu_full"          ; app cpu=4                              ; sleep 60
mark "memory_300"        ; app "cpu=0&live=300&rate=200"          ; sleep 60
mark "resize_up"         ; resize 2 2Gi                           ; sleep 60
mark "memory_700_cpu"    ; app "cpu=4&live=700"                   ; sleep 70
mark "shrink_app"        ; app "cpu=0&live=100&memlimit=$((500 * 1048576))" ; sleep 40
mark "resize_down"       ; resize 1 1Gi                           ; sleep 60
mark "cpu_full_again"    ; app cpu=4                              ; sleep 60
mark "resize_up_again"   ; resize 2 2Gi                           ; sleep 60
mark "resize_down_again" ; resize 1 1Gi                           ; sleep 60
mark "idle_again"        ; app "cpu=0&rate=0"                     ; sleep 15
mark "end"
end=$(date +%s)
sleep 3                                                             # let the last scrapes land
kill "${samplers[@]}"; wait "${samplers[@]}" || true; samplers=()
echo "restarts of the test pod: $(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].restartCount}')"

step "Checks"
python3 "$here/compare.py" "$out" "$pod" "$start" "$end"
