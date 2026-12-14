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
