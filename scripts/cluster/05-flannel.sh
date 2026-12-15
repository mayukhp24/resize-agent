#!/usr/bin/env bash
# Cluster install 05 of 06 (D-009): pod network.  Run WITHOUT sudo:  bash scripts/cluster/05-flannel.sh
#
# Downloads the Flannel release manifest (lib.sh: FLANNEL_VERSION), adds --iface=k8s0 so Flannel uses the fixed IP,
# saves the result as manifests/cluster/kube-flannel.yml (commit it), applies it, and waits for the node,
# Flannel and CoreDNS to be ready.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
need_user
start_log 05-flannel

out="$REPO_DIR/manifests/cluster/kube-flannel.yml"
url="https://github.com/flannel-io/flannel/releases/download/$FLANNEL_VERSION/kube-flannel.yml"

step "Cluster reachable"
kubectl get nodes -o wide

step "Flannel $FLANNEL_VERSION manifest"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
curl -fsSL -o "$tmp" "$url"
grep -q '"Network": "10.244.0.0/16"' "$tmp" || die "the manifest's network is not 10.244.0.0/16"
n=$(grep -c -- '- --kube-subnet-mgr$' "$tmp" || true)
[ "$n" = 1 ] || die "expected one '--kube-subnet-mgr' line in the manifest, found $n. Tell Claude."
sed -i -E "s/^([[:space:]]*)- --kube-subnet-mgr$/&\n\1- --iface=$NET_IFACE/" "$tmp"
[ "$(grep -c -- "- --iface=$NET_IFACE$" "$tmp")" = 1 ] || die "could not add --iface=$NET_IFACE"
{
  echo "# Flannel $FLANNEL_VERSION, from $url"
  echo "# Changed for the testbed (D-009): added --iface=$NET_IFACE to the kube-flannel container's args."
  cat "$tmp"
} > "$out"
grep -n -B2 -A1 -- "--iface=$NET_IFACE" "$out"

step "Apply"
kubectl apply -f "$out"
kubectl -n kube-flannel rollout status daemonset/kube-flannel-ds --timeout=180s
kubectl wait --for=condition=Ready "node/$NODE_NAME" --timeout=180s
kubectl -n kube-system rollout status deployment/coredns --timeout=180s

step "State"
kubectl get nodes -o wide
kubectl describe node "$NODE_NAME" | grep -E '^(Taints|Roles):|Container Runtime Version|Kubelet Version'
kubectl get pods -A -o wide

step "Done"
echo "Pod network is up. Next (no sudo): bash scripts/cluster/06-check-resize.sh"
