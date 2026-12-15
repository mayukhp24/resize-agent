#!/usr/bin/env bash
# Cluster install 02 of 06 (D-009): containerd and runc from the upstream releases.
# Run:  sudo bash scripts/cluster/02-containerd.sh
#
# Installs:  containerd (lib.sh: CONTAINERD_VERSION) into /usr/local/bin, its systemd unit into
#            /usr/local/lib/systemd/system, runc (RUNC_VERSION) as /usr/local/sbin/runc.
#            Downloads are checked against the sha256 files published with each release.
# Config:    /etc/containerd/config.toml from `containerd config default`, with SystemdCgroup = true.
#            An existing config is backed up first.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
need_root
start_log 02-containerd

dl=$(mktemp -d)
trap 'rm -rf "$dl"' EXIT
cd "$dl"

step "containerd $CONTAINERD_VERSION"
base="https://github.com/containerd/containerd/releases/download/v$CONTAINERD_VERSION"
tarball="containerd-$CONTAINERD_VERSION-linux-amd64.tar.gz"
curl -fsSLO "$base/$tarball"
curl -fsSLO "$base/$tarball.sha256sum"
verify_sha256 "$tarball" "$(awk '{print $1}' "$tarball.sha256sum")"
tar -C /usr/local -xzf "$tarball"
curl -fsSL -o containerd.service "https://raw.githubusercontent.com/containerd/containerd/v$CONTAINERD_VERSION/containerd.service"
install -D -m 644 containerd.service /usr/local/lib/systemd/system/containerd.service

step "runc $RUNC_VERSION"
runc_base="https://github.com/opencontainers/runc/releases/download/v$RUNC_VERSION"
curl -fsSLO "$runc_base/runc.amd64"
curl -fsSLO "$runc_base/runc.sha256sum"
verify_sha256 runc.amd64 "$(awk '$2 == "runc.amd64" || $2 == "*runc.amd64" {print $1}' runc.sha256sum)"
install -m 755 runc.amd64 /usr/local/sbin/runc

step "Config: systemd cgroup driver"
cfg=/etc/containerd/config.toml
install -d -m 755 /etc/containerd
if [ -e "$cfg" ]; then
  cp -p "$cfg" "$cfg.bak-$(date +%Y%m%d-%H%M%S)"
fi
/usr/local/bin/containerd config default > "$cfg"
if ! grep -q 'SystemdCgroup = true' "$cfg"; then
  n=$(grep -c 'SystemdCgroup = false' "$cfg" || true)
  [ "$n" = 1 ] || die "expected one 'SystemdCgroup = false' line in the default config, found $n. Tell Claude."
  sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' "$cfg"
fi
[ "$(grep -c 'SystemdCgroup = true' "$cfg")" = 1 ] || die "SystemdCgroup = true is not set exactly once in $cfg"
grep -n 'SystemdCgroup' "$cfg"

step "Start containerd"
systemctl daemon-reload
systemctl enable containerd
systemctl restart containerd
sleep 2
systemctl is-active containerd
/usr/local/bin/containerd --version
/usr/local/sbin/runc --version
/usr/local/bin/ctr version

step "Done"
echo "containerd and runc are installed. Next: sudo bash scripts/cluster/03-kube-packages.sh"
