#!/usr/bin/env bash
# Cluster install 06 of 06 (D-009): prove in-place resize works.  Run WITHOUT sudo:  bash scripts/cluster/06-check-resize.sh
#
# Starts manifests/cluster/resize-test-pod.yaml (500m CPU, 128Mi), resizes it up to 1 CPU / 256Mi and back down,
# and checks after each step that the container's cpu.max and memory.max changed and that it did not restart.
# Deletes the pod at the end.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
need_user
start_log 06-check-resize

pod=resize-test
kubectl delete pod "$pod" --ignore-not-found --wait=true > /dev/null

cgroup_limits() { kubectl exec "$pod" -- cat /sys/fs/cgroup/cpu.max /sys/fs/cgroup/memory.max | tr '\n' ' '; }

show() {
  kubectl get pod "$pod" -o jsonpath='qos={.status.qosClass} restarts={.status.containerStatuses[0].restartCount} status.resources={.status.containerStatuses[0].resources}{"\n"}'
  echo "cgroup (cpu.max, memory.max): $(cgroup_limits)"
}

# wait_limits "<cpu.max>" "<memory.max>": wait up to 30 s for the container's cgroup to show these values
wait_limits() {
  local want="$1 $2 " got=""
  for _ in $(seq 1 30); do
    got=$(cgroup_limits)
    [ "$got" = "$want" ] && return 0
    sleep 1
  done
  die "cgroup did not reach '$want' within 30 s (last seen: '$got')"
}

resize() {  # resize <cpu> <memory>
  kubectl patch pod "$pod" --subresource resize --patch \
    "{\"spec\":{\"containers\":[{\"name\":\"main\",\"resources\":{\"requests\":{\"cpu\":\"$1\",\"memory\":\"$2\"},\"limits\":{\"cpu\":\"$1\",\"memory\":\"$2\"}}}]}}"
}

step "Start test pod (500m CPU, 128Mi)"
kubectl apply -f "$REPO_DIR/manifests/cluster/resize-test-pod.yaml"
kubectl wait --for=condition=Ready "pod/$pod" --timeout=180s
wait_limits "50000 100000" "134217728"
show

step "Resize up: 1 CPU, 256Mi"
resize 1 256Mi
wait_limits "100000 100000" "268435456"
show

step "Resize down: 500m CPU, 128Mi"
resize 500m 128Mi
wait_limits "50000 100000" "134217728"
show

step "Restarts"
restarts=$(kubectl get pod "$pod" -o jsonpath='{.status.containerStatuses[0].restartCount}')
[ "$restarts" = 0 ] || die "the container restarted $restarts time(s); the resize was not in place"
echo "No restarts: both resizes were applied in place."

step "Clean up"
kubectl delete pod "$pod" --wait=false

step "Done"
echo "In-place resize works: cpu.max and memory.max followed both resizes without a restart."
