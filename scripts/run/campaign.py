#!/usr/bin/env python3
"""Run a list of measured runs one after the other, unattended, with a pause between them (D-023). No sudo.

    python3 scripts/run/campaign.py scripts/run/campaigns/pilot.txt            run the list
    python3 scripts/run/campaign.py scripts/run/campaigns/pilot.txt --dry      only print what would run

To keep it going when the terminal or the Remote Control session closes, start it as a user service:
    systemd-run --user --unit=campaign --collect --same-dir python3 scripts/run/campaign.py scripts/run/campaigns/pilot.txt
    journalctl --user -u campaign -f        follow it;   systemctl --user stop campaign    stop it (the current run cleans up and is marked failed)

Each line of the list: <config file> <folder name>. The run goes to experiments/results/<date>_<folder name>, with the date the
campaign started, so a campaign past midnight stays in one date. A folder that already exists is skipped, so a stopped campaign
can be started again and goes on where it stopped. A run that fails is kept and marked failed (run.py) and the campaign goes on;
if run.py refuses to start (the laptop isn't ready: speed limit, cores, browser, ...), the campaign stops, because every later
run would be refused too. The campaign's own log: ~/resize-agent-logs/campaigns/<date>_<list name>.log.

To stop between two runs, without cutting a run short: `touch ~/resize-agent-logs/campaigns/stop-after-run`. The campaign checks for
that file before each run and stops if it is there (the run in progress finishes first). Delete the file before starting again.
"""
import argparse
import datetime
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("list")
    p.add_argument("--gap", type=int, default=60, help="seconds of rest between two runs (default 60)")
    p.add_argument("--dry", action="store_true")
    a = p.parse_args()
    day = datetime.date.today().isoformat()
    entries = []
    for n, line in enumerate(Path(a.list).read_text().splitlines(), 1):
        line = line.split("#")[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 2 or not (REPO / parts[0]).is_file() or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", parts[1]):
            raise SystemExit(f"{a.list} line {n}: want '<config file> <folder name>' with an existing config: {line!r}")
        entries.append((parts[0], REPO / f"experiments/results/{day}_{parts[1]}"))
    names = [out.name for _, out in entries]
    if len(set(names)) != len(names):
        raise SystemExit(f"{a.list}: a folder name appears twice")
    logdir = Path.home() / "resize-agent-logs/campaigns"
    logdir.mkdir(parents=True, exist_ok=True)
    log = open(logdir / f"{day}_{Path(a.list).stem}.log", "a", buffering=1)

    def say(text):
        line = f"{time.strftime('%F %T')} {text}"
        log.write(line + "\n")
        try:
            print(line, flush=True)
        except OSError:
            pass   # no terminal any more; the log file still gets every line

    todo = [(c, o) for c, o in entries if not o.exists()]
    say(f"Campaign {a.list}: {len(entries)} runs, {len(entries) - len(todo)} already done, {len(todo)} to go, {a.gap} s between runs")
    if a.dry:
        for c, o in todo:
            say(f"  would run {c} -> {o.relative_to(REPO)}")
        return
    results = []
    stop_file = logdir / "stop-after-run"
    for i, (config, out) in enumerate(todo):
        if i:
            time.sleep(a.gap)
        if stop_file.exists():
            say(f"{stop_file} is there, so the campaign stops before {out.name}")
            break
        say(f"[{i + 1}/{len(todo)}] {config} -> {out.relative_to(REPO)}")
        err = logdir / "last_run_stderr.txt"
        with open(err, "w") as e:   # to a file, not a pipe: a full pipe would stall a long run
            rc = subprocess.run([sys.executable, str(REPO / "scripts/run/run.py"), str(REPO / config), "--out", str(out)],
                                stdout=subprocess.DEVNULL, stderr=e).returncode
        if not out.exists():
            why = err.read_text().strip().splitlines()
            say(f"run.py refused to start, so the campaign stops here: {why[-1] if why else f'exit code {rc}'}")
            break
        status = next((l[len("- Status: "):] for l in (out / "meta.md").read_text().splitlines() if l.startswith("- Status: ")), "unknown")
        results.append((out.name, status))
        say(f"[{i + 1}/{len(todo)}] {out.name}: {status}")
    say("Campaign finished: " + (", ".join(f"{n} {s.split(':')[0]}" for n, s in results) or "nothing ran"))


if __name__ == "__main__":
    main()
