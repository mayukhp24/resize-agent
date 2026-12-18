"""Once a second: the laptop's clock speed, processor temperature and speed limit, into a CSV. No sudo.

    python3 scripts/monitoring/host_sampler.py --out FILE.csv [--cores 0,2,4,6]

clock_ghz is the mean current clock of the given cores (default: the performance cores, 0 to 15), as the kernel reports it.
temp_c is the whole processor's temperature (coretemp, "package"). speed_limit_pct is max_perf_pct, which D-018 fixes at 65 for measured runs.
throttle_count_total counts the times the processor slowed itself down because it was too hot, since the laptop started.
on_charger is 1 while the charger is plugged in and 0 on battery (empty if the laptop has no charger entry); the power went off during runs
on 2026-12-18, and the processor isn't the same on battery (D-023).
These describe this laptop, so they are for checking runs, not features for the ML (CHECKLIST phase 9).
"""
import argparse
from pathlib import Path

from each_second import each_second

CPU = Path("/sys/devices/system/cpu")


def cores(text):
    """'0,2,4-6' -> [0, 2, 4, 5, 6]"""
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def main():
    p = argparse.ArgumentParser(description="Sample the laptop's clock speed, temperature and speed limit once a second.")
    p.add_argument("--out", required=True)
    p.add_argument("--cores", default="0-15")
    a = p.parse_args()
    clocks = [CPU / f"cpu{c}/cpufreq/scaling_cur_freq" for c in cores(a.cores)]
    hwmon = next(h for h in Path("/sys/class/hwmon").iterdir() if (h / "name").read_text().strip() == "coretemp")
    limit, throttle = CPU / "intel_pstate/max_perf_pct", CPU / "cpu0/thermal_throttle/package_throttle_count"
    mains = [p / "online" for p in Path("/sys/class/power_supply").glob("*")
             if (p / "type").exists() and (p / "type").read_text().strip() == "Mains" and (p / "online").exists()]

    def read():
        ghz = sum(int(f.read_text()) for f in clocks) / len(clocks) / 1e6
        charger = ("1" if any(f.read_text().strip() == "1" for f in mains) else "0") if mains else ""
        return [f"{ghz:.3f}", int((hwmon / "temp1_input").read_text()) / 1000, limit.read_text().strip(), throttle.read_text().strip(), charger]

    rows = each_second(a.out, ["clock_ghz", "temp_c", "speed_limit_pct", "throttle_count_total", "on_charger"], read)
    print(f"{rows} rows in {Path(a.out).name}")


if __name__ == "__main__":
    main()
