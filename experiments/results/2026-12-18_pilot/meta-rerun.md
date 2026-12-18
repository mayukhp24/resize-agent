- Commit: 1b94be0 (`scripts/checks/pilot/rerun.py`, rules fixed at f367d9a before any re-run; 1b94be0 adds only the power-cut rule, before any redo ran)
- Who / where: summary made in the cloud machine from the runs pushed in 1f952f7; the runs were made on the laptop
- Runs: `experiments/results/2026-12-18_pilot2-sessions-{python,go}-*` (7 folders), from `scripts/run/campaigns/pilot-rerun.txt` (19:22 to 20:15 IST) and
  `pilot-rerun-redo.txt` (21:23 to 21:44 IST, after a power cut at 20:14 and a reboot at 21:20; Mayukh re-ran `scripts/cluster/08-measured-runs.sh` first)
- Setup: as the pilot (meta.md), each size held 160 s (`scripts/run/configs/pilot2-sessions-*.toml`)
- Command: `python3 scripts/checks/pilot/rerun.py 2026-12-18` writes `rerun.md`
- Notes: pilot2-sessions-python-r3 ran 36 of its 480 measured seconds on battery; kept, status failed, replaced by r3b. go-r3 and python-r3b ran after the reboot,
  the other four before it.
