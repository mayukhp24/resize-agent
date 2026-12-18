# Testbed setup

The laptop is the only testbed. Record **exact** versions here as they are installed, so results can be reproduced.
Fill in every _TBD_ before the pilot sweep.

## Hardware
| Item | Value |
|---|---|
| Model | HyperX OMEN Gaming Laptop 15-ga0xxx |
| CPU | Intel i7-14650HX: 16 cores (8 performance, 8 efficiency), 24 threads. In Linux, CPUs 0–15 are the performance-core threads and 16–23 the efficiency cores (`/sys/devices/cpu_core/cpus`, `/sys/devices/cpu_atom/cpus`) |
| RAM | 24 GB DDR5 |
| Disk | One NVMe SSD, 954 GB (second M.2 slot empty) |
| GPU | RTX 5060 mobile (not needed for training; models are CPU tree models) |
| Power / thermal | Plugged in, other apps closed, log CPU frequency during runs |

## Software
| Item | Version | Notes |
|---|---|---|
| OS | Ubuntu 26.04.1 LTS desktop (amd64) | Native dual-boot with Windows 11 Home, installed 2026-12-15 (see below and D-008) |
| Kernel | 7.0.0-48-generic | `uname -r`, checked 2026-12-16. cgroup v2 confirmed: `stat -fc %T /sys/fs/cgroup/` prints `cgroup2fs` |
| CPU threads / RAM seen by Ubuntu | 24 / 22 GiB | `nproc`, `free -h` |
| git | 2.53.0 | Ubuntu package |
| GitHub CLI (`gh`) | 2.107.0 | GitHub's apt repo (cli.github.com/packages); signed in as mayukhp24 over HTTPS |
| Claude Code | 2.1.347 | Native installer, auto-updates on, so this changes. Not part of the measured stack |
| systemd | 259 (259.9-0ubuntu0.1) | `systemctl --version`, checked 2026-12-16 |
| sudo | sudo-rs 0.2.13 | Ubuntu 26.04's default sudo (Rust). Scripts use plain `sudo bash <script>` |
| NetworkManager | 1.54.3 | manages Wi-Fi and the `k8s0` dummy interface |
| iptables | 1.8.11 (nf_tables backend) | |
| Swap | 8 GB `/swap.img` at install | turned off by `scripts/cluster/01-host-prep.sh` (D-009) |
| containerd | 2.3.8 (commit 016b297) | upstream release files, checksum verified; `SystemdCgroup = true`. Installed 2026-12-16 |
| runc | 1.5.3 (libseccomp 2.6.1) | upstream release file, checksum verified |
| Kubernetes (kubeadm, kubelet) | 1.37.4 (`1.37.4-1.1`) | `pkgs.k8s.io` v1.37 repo, held; single node `omen`, API server on 10.250.0.1 (D-009) |
| kubectl | 1.37.4 | same repo, held; works from `mayukh24` without sudo (`~/.kube/config`) |
| Flannel | v0.28.11 (CNI plugin v1.10.0-flannel1) | pod CIDR `10.244.0.0/16`, `--iface=k8s0`; applied manifest in `manifests/cluster/kube-flannel.yml` |
| crictl (cri-tools) | not installed yet | `sudo apt-get install -y --allow-change-held-packages cri-tools` |
| JDK image | `eclipse-temurin:25.0.5.1_2-jdk-noble` (OpenJDK 25.0.5.1+2-LTS) | Docker Hub, pinned by digest `sha256:0538ad25…c210` in `scripts/checks/java-softmax/pod.yaml` (D-013); pulled straight by containerd |
| Python image | `python:3.14.11-slim-trixie` | Docker Hub, pinned by digest `sha256:03d49e06…ae2e` in `scripts/checks/python-gunicorn/pod.yaml` (D-014) |
| Gunicorn | 27.0.1 | PyPI, pinned by hash in the same file and in `apps/python/requirements.txt`; installed when the pod starts (D-021) |
| Flask (Python test apps) | 3.1.3, with Werkzeug 3.1.9, Jinja2 3.1.6, click 8.5.1, blinker 1.9.0, itsdangerous 2.2.0, MarkupSafe 3.0.4 | PyPI, every file pinned by hash in `apps/python/requirements.txt`; installed by the pod's init container with `pip --require-hashes` (D-021) |
| Maven image (builds the Java test apps) | `maven:3.9.16-eclipse-temurin-25-noble` | Docker Hub, pinned by digest `sha256:93b8a14e…0976` in `scripts/run/apps/java-app.yaml`; runs only in the init container (D-021) |
| Spring Boot (Java test apps) | 4.2.1 (Spring Framework 7.1.1, Tomcat 11.0.30, Jackson 3.1.9) | Maven Central; the versions come from Spring Boot's parent POM in `apps/java/pom.xml`. Open-source support until 31 Dec 2027 |
| Go image | `golang:1.27.5-trixie` (Go 1.27.5) | Docker Hub, pinned by digest `sha256:0927a69e…5f3c` in `scripts/checks/go-runtime/pod.yaml` (D-015) |
| Prometheus | 3.13.7 (long-term support) | `quay.io/prometheus/prometheus`, pinned by digest in `manifests/monitoring/` (D-016), as are the next three |
| cAdvisor | 0.61.1 | `ghcr.io/google/cadvisor`; reads every 0.5 s |
| node-exporter | 1.13.1 | `quay.io/prometheus/node-exporter` |
| Grafana | 13.3.3 | `docker.io/grafana/grafana`; live dashboard only |
| wrk2 | 4.0.0, commit `44a94c1`, with our patches (`resize-agent.3`, patch 0004 added 2026-12-17) | constant-rate load (D-017). Built by `scripts/loadgen/build.sh` with gcc 14.2.0 into `~/.local/bin/wrk2`; `wrk2 -v` shows the version. `wrk2-official` next to it has only the build fix and is used by the check |
| Python ML env | _TBD_ | LightGBM / XGBoost, pandas |

Cluster: single-node kubeadm, decided in D-009 and installed on 2026-12-16.

## Dual-boot install (done 2026-12-15)
Ubuntu was written to a USB stick with Rufus (ISO mode) and installed with the installer's **Manual installation**.

| Partition | Size | Use |
|---|---|---|
| nvme0n1p1 | 512 MB | EFI system partition (Windows' existing one), mounted as `/boot/efi`, **not formatted** |
| nvme0n1p2 | small | Microsoft reserved (MSR) |
| nvme0n1p3 | 852.29 GB | Windows C: (NTFS) |
| nvme0n1p5 | 100 GiB (107.37 GB) | Ubuntu `/` (ext4) |
| nvme0n1p4 | 1.06 GB | Windows Recovery |

- Boot loader installed on `nvme0n1` (the internal disk, not the USB). GRUB shows a menu at power-on: Ubuntu is the
  default after about 10 s; pick Windows Boot Manager for Windows. Both boot.
- Secure Boot left on. No Ubuntu disk encryption. No third-party / NVIDIA drivers. Ubuntu Pro skipped.
- Hostname `mayukh24-HyperX-OMEN`, user `mayukh24`. `sudo apt update && sudo apt full-upgrade -y` run after first boot.
- Firmware boot menu if needed: Esc, then F9.

### Windows side (changed to make room)
- **Device encryption (BitLocker) on C: is off.** It was turned off so C: could be shrunk. Re-encrypt or wipe the
  laptop before it goes for repair or sale.
- Hibernation and Fast Startup are off (`powercfg /h off`). Keep them off: a hibernated Windows leaves NTFS in a
  state Linux shouldn't touch.
- The page file and System Protection were turned off during the shrink. Check they are back on in Windows.

### Gotchas we hit
- **Windows Shrink stuck (34 GB, then 0)** even with hibernation, page file and restore points off, a big game
  uninstalled and `defrag C: /X` run. The real cause showed up only in Linux: `sudo ntfsresize -i -f /dev/nvme0n1p3`
  reported ~14,600 "extra cluster in $Bitmap" accounting errors. **Fix:** in Windows run `chkdsk C: /f` and reboot
  (twice, as ntfsresize says). After that Windows Shrink offered 69 GB more.
- With BitLocker partitions present, the Ubuntu installer only installs alongside Windows into space that is
  **already unallocated**; it would not shrink C: itself. Shrink in Windows Disk Management first.
- "Install Ubuntu alongside Windows Boot Manager" asked to resize a partition; Manual installation was clearer.
- Clock: Ubuntu keeps the hardware clock in UTC and Windows in local time, so Windows can show the wrong time after
  booting Ubuntu. If it does, in Windows (admin):
  `reg add "HKLM\SYSTEM\CurrentControlSet\Control\TimeZoneInformation" /v RealTimeIsUniversal /t REG_DWORD /d 1 /f`

## Claude Code and Remote Control (done 2026-12-16)
Lets Claude threads in the project run commands on the laptop. Installed with Anthropic's native installer
(`curl -fsSL https://claude.ai/install.sh | bash`, into `~/.local`, no sudo), signed in with `claude auth login`.

- Repo cloned with `gh repo clone mayukhp24/resize-agent` to `~/resize-agent`; git identity is
  `mayukhp24 <163581266+mayukhp24@users.noreply.github.com>`.
- To make the laptop reachable, leave this running in a terminal:
  `cd ~/resize-agent && claude remote-control --spawn worktree`. Each thread gets its own git worktree under
  `.claude/worktrees/` (git-ignored). Restart it after a reboot or if it exits (it gives up after ~10 min offline).
- Threads stop while the laptop sleeps: keep it on the charger with Automatic Suspend off when plugged in, lid open.
- The CLI sign-in expires (first one ends 9 to 12 Jan 2027): run `claude auth login` again before then.
- Claude can't type the sudo password, so sudo steps are run by hand.
- Close the browser and other apps during measured runs; Remote Control itself is one idle process.
- To watch what Claude runs on the laptop as it happens: `bash scripts/live/watch.sh` in a spare terminal
  ([`scripts/live/README.md`](../scripts/live/README.md)).

## Checks
```bash
stat -fc %T /sys/fs/cgroup/        # expect: cgroup2fs
kubectl version                    # server v1.37.4
kubectl get nodes                  # omen Ready
bash scripts/cluster/06-check-resize.sh   # in-place resize changes cpu.max / memory.max, no restart
bash scripts/checks/java-softmax/run.sh   # Java heap knob works live, before and after a resize (~4 min)
bash scripts/checks/python-gunicorn/run.sh   # Gunicorn workers change live, before and after a resize (~5 min, needs internet)
bash scripts/checks/go-runtime/run.sh   # Go follows a CPU resize by itself; its memory limit changes live (~6 min)
bash scripts/checks/monitoring/run.sh   # Prometheus has one fresh, correct sample per second (~13 min, needs the monitoring)
bash scripts/checks/loadgen/run.sh   # wrk2 holds its rate, reports the right latency, takes no CPU from a busy pod (~12 min, cap the speed first)
bash scripts/checks/java-knob-load/run.sh   # the Java heap limit changes memory and p99 under load (~65 min, set the speed limit to 65 first)
bash scripts/checks/java-heap-need/run.sh   # real heap sweet spot of four app versions, and which formula finds it (~95 min, speed limit 65)
bash scripts/checks/java-heap-need/decide.sh   # D-020's heap need formula against two others on four more versions (~95 min, speed limit 65)
```

## Runs
One run = one config file, through the run driver ([`scripts/run/README.md`](../scripts/run/README.md)). Speed limit 65 first; it refuses to start otherwise.
```bash
python3 scripts/run/run.py scripts/run/configs/driver-test-java.toml     # ~4 min; also -python, -go
python3 scripts/run/run.py scripts/run/configs/driver-test-java.toml --try   # quick try at any speed, into ~/resize-agent-logs/tries/
python3 scripts/run/run.py scripts/run/configs/smoke-keywords-java.toml --try   # a study test app (apps/README.md); also -python, -go, smoke-sessions-*, and -aws-size
```
The test apps are built inside the pod when it starts (D-021). Maven's downloads and Go's build cache stay in `/var/cache/resize-agent` on the laptop,
so only the first build of each downloads; after changing an app, make one `--try` before measured runs. To start the caches from empty:
`sudo rm -rf /var/cache/resize-agent` (the next pod creates the folder again).

## Steps
_Being written as the week-1 proof of concept is done._

### Cluster (D-009)
Scripts and run order: [`scripts/cluster/README.md`](../scripts/cluster/README.md). Root steps (01 to 04) are run by
Mayukh with `sudo bash ...` after reading them; Claude runs 05 and 06 without sudo and checks each log in
`~/resize-agent-logs/cluster/`. Pinned versions are in `scripts/cluster/lib.sh`; the kubeadm and kubelet settings are
in `manifests/cluster/kubeadm.yaml`.

### Monitoring (D-016)
No sudo needed. About 660 MB to download the first time.
- Install or update: `kubectl apply -k manifests/monitoring`. Remove: `kubectl delete -k manifests/monitoring` (also deletes the stored data).
- Open the dashboard, in a browser on the laptop: <http://10.110.40.182:3000/d/pod-resize>. No login, no command needed. It lists the pods in
  the `default` namespace and is empty while none is running. The address stays the same until the monitoring is removed and installed
  again; `kubectl get svc -n monitoring` shows the current one.
- If that doesn't open: run `kubectl port-forward -n monitoring svc/grafana 3000:3000`, leave that terminal open, and go to
  <http://localhost:3000/d/pod-resize>. "Unable to connect" there means the command isn't running.
- Ask Prometheus directly: port 9090 on the address `kubectl get svc -n monitoring prometheus` shows.
- Switch Grafana off for a measured run: `kubectl scale -n monitoring deploy/grafana --replicas=0` (back on: `--replicas=1`).
- Prometheus keeps 15 days or 9 GB, whichever comes first. It should survive a reboot (not tested yet), but not deleting the Prometheus pod or changing
  its settings, so every run must export what it needs to `experiments/results/`.

### Load generator (D-017)
No sudo needed.
- Build or rebuild: `bash scripts/loadgen/build.sh` (about 2 minutes, needs internet).
- Send load: `bash scripts/loadgen/load.sh URL RATE SECONDS CONNECTIONS OUT`, for example
  `bash scripts/loadgen/load.sh http://<pod IP>:8080/ 1000 600 50 <run folder>/load`. It writes wrk2's report, one line per request (zipped) and one row per second.
- wrk2's own report leaves out the first 10 s. The other two files contain everything.

### Before measured runs, after each boot (D-018, D-023)
`sudo bash scripts/cluster/08-measured-runs.sh` sets the speed limit to 65, keeps everything except the test pods on CPUs 8 to 23, and pauses
Ubuntu's automatic updates (apt timers stopped, snaps held for 24 h). All of it lasts until the next reboot; `sudo bash scripts/cluster/08-measured-runs.sh undo`
puts it back earlier. The run driver refuses a measured run if any of it is missing, and also if a browser is open or the charger is out.

### Processor speed limit for measured runs
Needs sudo and is lost at every reboot. Part of `08-measured-runs.sh` above. With turbo free, a busy pod does about 5% less work as soon as other cores wake up (LOG 2026-12-16).
- Cap: `echo 65 | sudo tee /sys/devices/system/cpu/intel_pstate/max_perf_pct` (performance cores then stay at 3.3 GHz)
- Back to normal: `echo 100 | sudo tee /sys/devices/system/cpu/intel_pstate/max_perf_pct`
- See the current value: `cat /sys/devices/system/cpu/intel_pstate/max_perf_pct`
- 65 is the highest value that stays steady whatever else runs (D-018). To test again: `bash scripts/checks/cpu-speed/run.sh`, then
  `sudo bash scripts/cluster/07-speed-limit-test.sh` in a second terminal.

### Experiments
1. Deploy test app: through the run driver (above); the apps are in `apps/`
2. Resize in place: `kubectl patch pod <pod> --subresource resize --patch '...'`
3. Start load: `scripts/loadgen/load.sh` (above)
4. Start sampler: `python3 scripts/monitoring/cgroup_sampler.py --pod <pod> --out <run folder>/cgroup.csv` (stops when the container ends)

## Known quirks
- When pasting commands into a terminal, copy only the command lines, never the ``` lines around a code block. Bash
  reads a ``` line as a command substitution: the terminal still shows a prompt but hides all output, and the rest of
  the paste waits to run when that shell exits. If a terminal goes silent like this, don't close it or type `exit`:
  find its shells with `ps -t pts/N` from another terminal and end them with `kill -9` (2026-12-16, see LOG.md).
- Kubelet reservations (D-010, set 2026-12-16): `systemReserved` 1 CPU / 4Gi, `kubeReserved` 500m / 512Mi, eviction at
  `memory.available` < 500Mi. Node allocatable is 22.5 CPU / 17.7 GiB, and all pods together are capped at 18.2 GiB
  (`kubepods.slice/memory.max` = 19511435264). They are in `/var/lib/kubelet/config.yaml` (backup:
  `config.yaml.bak`), the `kubelet-config` ConfigMap, and `manifests/cluster/kubeadm.yaml` for rebuilds.
- Close Firefox and other apps during measured runs: with it open the desktop used about 3.3 GiB more and ~0.15 cores.
- `kubeadm init` warns that hostname `omen` can't be resolved. Harmless: the node is reached by 10.250.0.1.
  `echo "10.250.0.1 omen" | sudo tee -a /etc/hosts` silences it.
- ZGC waits 300 s by default before giving unused heap back (`ZUncommitDelay`). Both Java knob checks used 10 s; the value for
  the experiments is still to be chosen. Even with 10 s, the pod's memory took about 70 s to come down after the heap limit was lowered from 1536 to 512 MiB.
- `jcmd <pid> VM.set_flag SoftMaxHeapSize` takes plain bytes only. `384m` is stored as 384 **bytes** and still prints
  "Command executed successfully". A value above `-Xmx` is rejected with an error.
- ZGC's heap is counted as `shmem` (inside `file`) in the pod's `memory.stat`, not as `anon`. The samplers must record `shmem`.
- The slim Python image has no `kill` program. Send signals through the shell, which has one built in:
  `kubectl exec <pod> -- sh -c 'kill -TTIN 1'`.
- Kubernetes checks a memory decrease against two readings: the container's, which is live, and the pod's, which can be up to
  15 s old. A decrease asked for right after memory was freed can be refused once and only goes through on a later retry. We
  saw 10 to 23 s. Read `memory.max` to know when it has happened.
- In the "cannot decrease memory limits" message, the number on the `container` line is really the pod's (a slip in the
  Kubernetes 1.37.4 source), so it can look smaller than the limit it complains about.
- Pods have `memory.oom.group` = 1 (the Kubernetes default on cgroup v2): if one process runs out of memory, the kernel
  kills the whole container.
- Go's `GOMAXPROCS` is never below 2 in a pod, even with a limit of 0.4 CPU, and setting it anywhere (environment variable or code) stops
  Go from following the pod's CPU limit. `runtime.SetDefaultGOMAXPROCS()` turns that back on.
- Go ignores a `go.mod` directly in `/tmp` and then fails with "go.mod file not found". Build in another folder.
- The kubelet's own cAdvisor (`/metrics/cadvisor`) refreshes only every 10 to 18 s. Scraping it every second just repeats old numbers; use
  our cAdvisor in the `monitoring` namespace.
- cAdvisor doesn't report `shmem`. `container_memory_rss` is only `anon`, so for Java with ZGC it leaves the heap out. Take `shmem` from
  `cgroup_sampler.py`.
- Make containerd's config with sudo (`02-containerd.sh` does). `containerd config default` fills in the user id of whoever runs it, so typed
  without sudo it gives containerd's socket to that user, and any program of theirs could then control containerd, which amounts to root.
  That happened here and was fixed on 2026-12-16: `uid` and `gid` set back to 0 in `/etc/containerd/config.toml`, containerd restarted.
  `stat -c '%U' /run/containerd/containerd.sock` should print `root`. Pods keep running through a containerd restart.
