#!/usr/bin/env bash
# Cluster install 01 of 06 (D-009): prepare the host.  Run:  sudo bash scripts/cluster/01-host-prep.sh
#
# Changes:  swap off now and at boot (the /etc/fstab line is commented out, a copy is kept as /etc/fstab.pre-k8s);
#           overlay and br_netfilter kernel modules loaded now and at boot;
#           IP forwarding and bridge netfilter sysctls on;
#           a dummy network interface k8s0 with 10.250.0.1, through NetworkManager.
# Safe to run twice. Stops before changing anything if the firewall (ufw) is active.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
need_root
start_log 01-host-prep

step "Firewall (ufw)"
if command -v ufw >/dev/null; then
  ufw_status=$(ufw status verbose)
  echo "$ufw_status"
  [[ $ufw_status != *"Status: active"* ]] || die "ufw is active. Nothing was changed. Tell Claude: pod traffic needs firewall rules first."
else
  echo "ufw not installed"
fi

step "Swap off"
swapoff -a
[ -e /etc/fstab.pre-k8s ] || cp -p /etc/fstab /etc/fstab.pre-k8s
sed -i -E '/^[^#].*[[:space:]]swap[[:space:]]/ s/^/# swap disabled for Kubernetes (D-009): /' /etc/fstab
systemctl daemon-reload
[ -z "$(swapon --noheadings --show)" ] || die "swap is still on"
! grep -Eq '^[^#].*[[:space:]]swap[[:space:]]' /etc/fstab || die "an active swap line is still in /etc/fstab"
grep -n swap /etc/fstab || true
echo "Swap is off. The 8 GB /swap.img file is left in place; it can be deleted later if the space is needed."

step "Kernel modules"
printf 'overlay\nbr_netfilter\n' > /etc/modules-load.d/k8s.conf
modprobe overlay
modprobe br_netfilter
lsmod | grep -E '^(overlay|br_netfilter) '

step "sysctl"
cat > /etc/sysctl.d/99-kubernetes.conf <<'CONF'
net.ipv4.ip_forward = 1
net.bridge.bridge-nf-call-iptables = 1
net.bridge.bridge-nf-call-ip6tables = 1
CONF
sysctl --system > /dev/null
sysctl net.ipv4.ip_forward net.bridge.bridge-nf-call-iptables net.bridge.bridge-nf-call-ip6tables

step "Fixed IP $FIXED_IP on dummy interface $NET_IFACE"
if ! nmcli connection show "$NET_IFACE" > /dev/null 2>&1; then
  nmcli connection add type dummy ifname "$NET_IFACE" con-name "$NET_IFACE" \
    ipv4.method manual ipv4.addresses "$FIXED_IP/32" ipv6.method disabled connection.autoconnect yes
fi
nmcli connection up "$NET_IFACE"
ip -br addr show "$NET_IFACE"
has_fixed_ip || die "$FIXED_IP is not on $NET_IFACE"

step "Done"
echo "Host prep finished. Next: sudo bash scripts/cluster/02-containerd.sh"
