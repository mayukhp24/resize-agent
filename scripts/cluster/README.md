# Cluster install scripts (D-009)

These build the single-node kubeadm cluster on the Ubuntu testbed. Every pinned version and address is in
[`lib.sh`](lib.sh). The kubeadm and kubelet settings are in [`manifests/cluster/kubeadm.yaml`](../../manifests/cluster/kubeadm.yaml).

## Before you start
```bash
cd ~/resize-agent
git checkout main && git pull
```
Read each script before you run it. Each one prints what it does and saves its output under
`~/resize-agent-logs/cluster/` (only your account can read it), so Claude can check the result without sudo.
If a script stops with `ERROR:`, nothing after that line ran. Send Claude the last lines.

## Order
| # | Command | Who | What it does |
|---|---|---|---|
| 1 | `sudo bash scripts/cluster/01-host-prep.sh` | Mayukh | Swap off, `overlay` and `br_netfilter` modules, IP forwarding, dummy interface `k8s0` with `10.250.0.1` |
| 2 | `sudo bash scripts/cluster/02-containerd.sh` | Mayukh | containerd and runc from upstream (checksums verified), systemd cgroup driver |
| 3 | `sudo bash scripts/cluster/03-kube-packages.sh` | Mayukh | kubelet, kubeadm and kubectl from `pkgs.k8s.io`, held at one version |
| 4 | `sudo bash scripts/cluster/04-kubeadm-init.sh` | Mayukh | `kubeadm init`, then `~/.kube/config` for your account |
| 5 | `bash scripts/cluster/05-flannel.sh` | Claude (no sudo) | Flannel on `k8s0`, waits for node `omen` to be Ready |
| 6 | `bash scripts/cluster/06-check-resize.sh` | Claude (no sudo) | Resizes a test pod in place and checks `cpu.max` and `memory.max` |
| 7 | `sudo bash scripts/cluster/07-speed-limit-test.sh` | Mayukh | Only for the processor speed test (`scripts/checks/cpu-speed/`): sets the speed limits the test asks for, then goes back to normal |

After that, idle CPU and memory use is measured and reservations are added to the kubelet config. That is one more
short root step, written once the numbers are known.

`05-flannel.sh` saves the manifest it applied as `manifests/cluster/kube-flannel.yml`; commit that file.

On 2026-12-16 steps 02 to 04 were typed in by hand as the equivalent plain commands (same versions and settings),
and 05 and 06 were run as scripts. `crictl` was not installed then; `03` now installs `cri-tools`.

## Start over
```bash
sudo kubeadm reset -f        # removes the cluster, keeps the packages; reboot afterwards to clear leftover iptables rules
rm -f ~/.kube/config
```
Then run `04-kubeadm-init.sh` again.

## Remove everything
```bash
sudo kubeadm reset -f
sudo apt-mark unhold kubelet kubeadm kubectl cri-tools kubernetes-cni
sudo apt-get purge -y kubelet kubeadm kubectl cri-tools kubernetes-cni
sudo rm -f /etc/apt/sources.list.d/kubernetes.list /etc/apt/keyrings/kubernetes-apt-keyring.asc /etc/crictl.yaml
sudo systemctl disable --now containerd
sudo rm -f /usr/local/bin/containerd* /usr/local/bin/ctr /usr/local/sbin/runc /usr/local/lib/systemd/system/containerd.service
sudo rm -rf /etc/containerd /etc/cni/net.d
sudo nmcli connection delete k8s0
sudo rm -f /etc/modules-load.d/k8s.conf /etc/sysctl.d/99-kubernetes.conf
sudo cp /etc/fstab.pre-k8s /etc/fstab && sudo swapon -a
```
Reboot afterwards. Windows is never touched.
