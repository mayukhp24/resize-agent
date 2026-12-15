# Log

Newest entry at the top. One entry per experiment, failure or fix. Copy the template.

```
## YYYY-MM-DD: <short title>  (<who>)
- **Goal:**
- **What we ran:** (commit, script, config)
- **Result:** (link to experiments/results/... if any)
- **Problem / failure:**
- **Workaround / fix:**
- **Next:**
```

---

## 2026-12-16: Kubernetes 1.37 cluster installed, in-place resize verified  (Mayukh)
- **Goal:** build the D-009 cluster and confirm that an in-place resize changes the container's cgroup limits.
- **What we ran:** `01-host-prep.sh` with sudo; steps 02 to 04 typed in by hand as the equivalent plain commands
  (containerd 2.3.8 and runc 1.5.3 from upstream with checksums checked, `SystemdCgroup = true`; kubelet, kubeadm,
  kubectl `1.37.4-1.1` from `pkgs.k8s.io`, held; `kubeadm init --config manifests/cluster/kubeadm.yaml`). Then
  `05-flannel.sh` and `06-check-resize.sh` without sudo. Logs for 05 and 06 are in `~/resize-agent-logs/cluster/`.
- **Result:** `kubeadm init` succeeded at 01:24 IST. Node `omen` Ready on v1.37.4 at 10.250.0.1, containerd 2.3.8,
  no taints, all 8 system pods Running with 0 restarts. Kubelet runs with `cgroupDriver=systemd`,
  `cpuManagerPolicy=none`, `memoryManagerPolicy=None`, `failSwapOn=true`; swap off.
  Resize check on a Guaranteed busybox pod (no restart at any stage, QoS stayed Guaranteed):

  | Stage | `cpu.max` | `memory.max` | Restarts |
  |---|---|---|---|
  | Start: 500m, 128Mi | 50000 100000 | 134217728 | 0 |
  | Up: 1 CPU, 256Mi | 100000 100000 | 268435456 | 0 |
  | Down: 500m, 128Mi | 50000 100000 | 134217728 | 0 |

  This shows Kubernetes changes the limits in place; it says nothing yet about whether the runtimes use them.
  Idle snapshot over 60 s (Firefox and Claude open, cluster ~3 min old, so not used for sizing): pods ~0.11 cores
  and ~390 MiB anon; system services ~0.05 cores; desktop session ~0.15 cores and ~3.3 GiB anon; ~17 GiB available.
  Node allocatable memory is 22.6 GiB because no reservations are set yet.
- **Problem / failure:** `kubeadm init` warned that hostname `omen` could not be resolved (harmless). `crictl` is
  missing: the 1.37 packages don't pull in `cri-tools`, so `03-kube-packages.sh` now installs it explicitly.
- **Workaround / fix:** see above. Reservations to be set from a measurement with the browser closed.
- **Next:** set `systemReserved` / `kubeReserved`; then the Java `SoftMaxHeapSize` check inside a pod.

## 2026-12-16: Pre-checks for the Kubernetes install  (Mayukh)
- **Goal:** confirm the laptop is ready for the D-009 cluster before writing the install scripts.
- **What we ran:** read-only checks through Remote Control, no sudo: swap, network, disk, ports, existing container
  tools, kernel modules, sysctls, cgroup files, sudo version, package repo reachability.
- **Result:** no blockers. Swap on (8 GB `/swap.img`, unused). IP forwarding off; `overlay` and `br_netfilter` not
  loaded but available, as are `dummy` and `vxlan`. No containerd, Docker or Kubernetes installed; ports 6443, 2379,
  2380, 10250, 10256, 10257, 10259 free. 78 GB disk free, 18 GiB RAM available. cgroup v2, AppArmor and NTP on.
  sudo is sudo-rs 0.2.13. `pkgs.k8s.io` v1.37 has kubeadm up to 1.37.4. Pod cgroup files under `/sys/fs/cgroup`
  are readable without sudo. CPUs 0–15 are performance-core threads, 16–23 efficiency cores. No experiments run.
- **Problem / failure:** none. The firewall (ufw) status needs root, so `01-host-prep.sh` prints it and stops if it is active.
- **Next:** Mayukh reviews and runs `scripts/cluster/01` to `04`; Claude runs `05` and `06`.

## 2026-12-16: Claude Code and Remote Control on the Ubuntu testbed  (Mayukh)
- **Goal:** let Claude threads in the project run commands on the laptop, and close the open Ubuntu checks.
- **What we ran:** Claude Code native installer, `claude auth login`, GitHub CLI from GitHub's apt repo, `gh auth login`,
  `gh repo clone`, then `claude remote-control --spawn worktree` in `~/resize-agent`. A project thread then ran
  read-only checks on the laptop through Remote Control.
- **Result:** connection works. Kernel 7.0.0-48-generic, `/sys/fs/cgroup` is `cgroup2fs` (cgroup v2), 24 CPU threads,
  22 GiB RAM visible. Versions in `SETUP.md`. No experiments run.
- **Problem / failure:** right after sign-in, `claude doctor` said it couldn't verify Remote Control eligibility
  (feature-flag service unreachable). `claude remote-control` connected anyway on the first try.
- **Workaround / fix:** none needed.
- **Next:** plan the Kubernetes 1.35+ setup (kubeadm agreed in principle) before installing anything.

## 2026-12-15: Dual-boot Ubuntu testbed installed  (Mayukh)
- **Goal:** native Linux on the laptop for the testbed (D-008), with Windows kept. At least 60 GB for Ubuntu, ideally 100 GB,
  so Kubernetes image garbage collection and disk-pressure eviction don't kick in during runs.
- **What we ran:** Ubuntu 26.04.1 LTS USB (Rufus, ISO mode); Windows Disk Management Shrink; Ubuntu installer,
  Manual installation. Final layout is in `SETUP.md`.
- **Result:** Ubuntu on a 100 GiB ext4 partition next to Windows; GRUB boots both; `apt full-upgrade` done.
  No experiments run.
- **Problem / failure:** Windows Shrink offered only 34 GB, then 0 after taking that. Turning off hibernation, the
  page file and System Protection, deleting the restore point, uninstalling a large game and `defrag C: /X` didn't
  help. `fsutil volume querycluster` on the blocking cluster returned "Error 2" (no file owns it). Turning off
  device encryption (BitLocker) didn't help either. GParted's NTFS shrink then failed: `ntfsresize -i -f` reported
  ~14,600 "extra cluster in $Bitmap" mismatches, i.e. the NTFS free-space map was inconsistent.
- **Workaround / fix:** `chkdsk C: /f` in Windows plus reboots. Shrink then offered 69 GB more; C: shrunk to leave exactly
  100.00 GB unallocated. Lesson: when Shrink stops early and no file owns the blocking cluster, check the volume with
  `chkdsk /f` (or `ntfsresize -i` from a live USB) before anything else.
- **Next:** install Claude Code with Remote Control on Ubuntu; record kernel version and confirm cgroup v2; plan the
  Kubernetes setup (kubeadm agreed in principle) before installing anything.

## 2026-12-13: Repo set up  (Claude, for Mayukh)
- **Goal:** one shared place for code, results and project state.
- **What we ran:** created the folder layout and docs.
- **Next:** week-1 proof of concept (see STATUS.md).
