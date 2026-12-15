#!/usr/bin/env bash
# Cluster install 04 of 06 (D-009): create the cluster.  Run:  sudo bash scripts/cluster/04-kubeadm-init.sh
#
# Checks the host is ready, validates manifests/cluster/kubeadm.yaml, pulls the control-plane images, runs
# `kubeadm init`, then copies the admin kubeconfig to ~/.kube/config for your account so kubectl works without sudo.
# The log in ~/resize-agent-logs/cluster/ includes a join token; it stays readable only by you.
# Stops without changing anything if a cluster already exists.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
need_root
start_log 04-kubeadm-init

config="$REPO_DIR/manifests/cluster/kubeadm.yaml"

step "Pre-flight"
[ ! -e /etc/kubernetes/admin.conf ] || die "a cluster already exists (/etc/kubernetes/admin.conf). See scripts/cluster/README.md to start over."
has_fixed_ip || die "$FIXED_IP is not on $NET_IFACE; run 01-host-prep.sh first"
[ -z "$(swapon --noheadings --show)" ] || die "swap is on; run 01-host-prep.sh first"
systemctl is-active --quiet containerd || die "containerd is not running; run 02-containerd.sh first"
command -v kubeadm > /dev/null || die "kubeadm is missing; run 03-kube-packages.sh first"
grep -q "advertiseAddress: $FIXED_IP" "$config" || die "kubeadm.yaml does not use $FIXED_IP (lib.sh)"
grep -q "name: $NODE_NAME$" "$config" || die "kubeadm.yaml does not name the node $NODE_NAME (lib.sh)"
grep -q "kubernetesVersion: v${K8S_PKG_VERSION%%-*}$" "$config" || die "kubeadm.yaml's kubernetesVersion does not match $K8S_PKG_VERSION (lib.sh)"
echo "Host is ready."

step "Validate $config"
kubeadm config validate --config "$config"

step "Pull control-plane images"
kubeadm config images pull --config "$config"

step "kubeadm init"
kubeadm init --config "$config"

step "kubeconfig for $(run_user)"
user=$(run_user); group=$(id -gn "$user"); home=$(run_home)
install -d -m 700 -o "$user" -g "$group" "$home/.kube"
install -m 600 -o "$user" -g "$group" /etc/kubernetes/admin.conf "$home/.kube/config"
echo "Wrote $home/.kube/config"

step "Node"
kubectl --kubeconfig /etc/kubernetes/admin.conf get nodes -o wide
echo "The node shows NotReady until the pod network is installed in the next step."

step "Done"
echo "Cluster created. Next (no sudo): bash scripts/cluster/05-flannel.sh"
