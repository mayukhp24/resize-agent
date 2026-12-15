#!/usr/bin/env bash
# Cluster install 03 of 06 (D-009): kubeadm, kubelet and kubectl from the official Kubernetes apt repo.
# Run:  sudo bash scripts/cluster/03-kube-packages.sh
#
# Adds:      the pkgs.k8s.io repo for K8S_MINOR (signing key in /etc/apt/keyrings/kubernetes-apt-keyring.asc).
# Installs:  kubelet, kubeadm, kubectl at K8S_PKG_VERSION, plus cri-tools (crictl; the 1.37 packages do not pull it in),
#            then holds them so apt upgrades leave them alone.
# Config:    /etc/crictl.yaml pointing crictl at containerd.
# The kubelet restarts every few seconds until `kubeadm init` (step 04) gives it a config. That is expected.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
need_root
start_log 03-kube-packages

systemctl is-active --quiet containerd || die "containerd is not running; run 02-containerd.sh first"

step "Kubernetes apt repo ($K8S_MINOR)"
install -d -m 755 /etc/apt/keyrings
curl -fsSL -o /etc/apt/keyrings/kubernetes-apt-keyring.asc "https://pkgs.k8s.io/core:/stable:/$K8S_MINOR/deb/Release.key"
chmod 644 /etc/apt/keyrings/kubernetes-apt-keyring.asc
echo "deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.asc] https://pkgs.k8s.io/core:/stable:/$K8S_MINOR/deb/ /" \
  > /etc/apt/sources.list.d/kubernetes.list
apt-get update

step "Install kubelet, kubeadm, kubectl $K8S_PKG_VERSION"
apt-get install -y "kubelet=$K8S_PKG_VERSION" "kubeadm=$K8S_PKG_VERSION" "kubectl=$K8S_PKG_VERSION" cri-tools
apt-mark hold kubelet kubeadm kubectl cri-tools kubernetes-cni
systemctl enable kubelet

step "crictl config"
cat > /etc/crictl.yaml <<'CONF'
runtime-endpoint: unix:///run/containerd/containerd.sock
image-endpoint: unix:///run/containerd/containerd.sock
CONF

step "Versions"
kubeadm version -o short
kubelet --version
kubectl version --client
crictl --version
crictl info > /dev/null && echo "crictl can reach containerd"
ls /opt/cni/bin
apt-mark showhold

step "Done"
echo "Kubernetes packages are installed and held. Next: sudo bash scripts/cluster/04-kubeadm-init.sh"
