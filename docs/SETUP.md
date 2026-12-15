# Testbed setup

The laptop is the only testbed. Record **exact** versions here as they are installed, so results can be reproduced.
Fill in every _TBD_ before the pilot sweep.

## Hardware
| Item | Value |
|---|---|
| Model | HyperX OMEN Gaming Laptop 15-ga0xxx |
| CPU | Intel i7-14650HX |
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
| Docker | _TBD_ | |
| kind | _TBD_ | |
| Kubernetes | _TBD_ (≥ 1.35) | in-place pod resize is stable from 1.35 |
| kubectl | _TBD_ | |
| JDK image | _TBD_ | must be a JDK (not JRE) so `jcmd` is available; ZGC |
| Python / Gunicorn | _TBD_ | |
| Go | _TBD_ | |
| k6 | _TBD_ | constant-arrival-rate load |
| Python ML env | _TBD_ | LightGBM / XGBoost, pandas |

Docker / kind rows: the cluster tool is not decided yet. kubeadm is agreed in principle and will be planned before
anything is installed; this table and the steps below will be updated then.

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

## Checks
```bash
stat -fc %T /sys/fs/cgroup/        # expect: cgroup2fs
kubectl version                    # server ≥ v1.35
```

## Steps
_To be written as the week-1 proof of concept is done. The cluster steps below still assume kind and will be
rewritten once the cluster tool is decided._

1. Create cluster: `kind create cluster --config manifests/kind-config.yaml` (_TBD_)
2. Deploy test app: _TBD_
3. Resize in place: `kubectl patch pod <pod> --subresource resize --patch '...'`
4. Start sampler: _TBD_

## Known quirks
- ZGC uncommits memory slowly by default; consider a small `-XX:ZUncommitDelay` for experiments.
