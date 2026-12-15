# Shared settings and helpers for scripts/cluster/*.sh (D-009). Sourced by the other scripts, not run on its own.
# Every pinned version lives here, so a change is one line and shows up in review.
# FIXED_IP, NODE_NAME and the Kubernetes version also appear in manifests/cluster/kubeadm.yaml; 04 checks they match.

FIXED_IP=10.250.0.1          # cluster address on the dummy interface (home network is outside 10.0.0.0/8)
NET_IFACE=k8s0               # dummy network interface that carries FIXED_IP
NODE_NAME=omen
K8S_MINOR=v1.37              # pkgs.k8s.io repo
K8S_PKG_VERSION=1.37.4-1.1   # kubelet, kubeadm, kubectl package version
CONTAINERD_VERSION=2.3.8     # containerd 2.3 LTS
RUNC_VERSION=1.5.3           # the runc version containerd v2.3.8 pins (script/setup/runc-version)
FLANNEL_VERSION=v0.28.11

REPO_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)

die()  { echo "ERROR: $*" >&2; exit 1; }
step() { echo; echo "== $*"; }

need_root() {
  [ "$(id -u)" -eq 0 ] || die "run this with: sudo bash $0"
  [ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != root ] || die "run it with sudo from your own account, not from a root shell"
}
need_user() {
  [ "$(id -u)" -ne 0 ] || die "run this without sudo: bash $0"
}

# The account that started the script (through sudo or not), and its home folder.
run_user() { echo "${SUDO_USER:-$(id -un)}"; }
run_home() { getent passwd "$(run_user)" | cut -d: -f6; }

# start_log <name>: copy everything the script prints to ~/resize-agent-logs/cluster/<name>-<time>.log
# (readable only by you), so Claude can read the result without sudo.
start_log() {
  local user home dir
  user=$(run_user); home=$(run_home); dir="$home/resize-agent-logs/cluster"
  mkdir -p "$dir"
  chmod 700 "$home/resize-agent-logs" "$dir"
  LOG_FILE="$dir/$1-$(date +%Y%m%d-%H%M%S).log"
  : > "$LOG_FILE"
  chmod 600 "$LOG_FILE"
  if [ "$(id -u)" -eq 0 ]; then
    chown -R "$user:$(id -gn "$user")" "$home/resize-agent-logs"
  fi
  exec > >(tee -a "$LOG_FILE") 2>&1
  echo "Log: $LOG_FILE"
  echo "Started $(date -Is) on $(hostname), repo at $(git -c safe.directory="$REPO_DIR" -C "$REPO_DIR" rev-parse --short HEAD 2>/dev/null || echo unknown)"
}

# verify_sha256 <file> <expected hash>
verify_sha256() {
  local got
  got=$(sha256sum "$1" | awk '{print $1}')
  [ -n "$2" ] && [ "$got" = "$2" ] || die "checksum mismatch for $1 (expected '$2', got '$got')"
  echo "sha256 ok: $1"
}

# has_fixed_ip: true when FIXED_IP is on NET_IFACE
has_fixed_ip() {
  local addrs
  addrs=$(ip -4 -o addr show dev "$NET_IFACE" 2>/dev/null || true)
  [[ $addrs == *" $FIXED_IP/"* ]]
}
