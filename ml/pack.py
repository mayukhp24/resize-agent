"""Make the offline training kit: a folder with only what the ML needs, to open in VS Code. Same layout as the repository, so the code runs unchanged.

    python3 ml/pack.py OUT_FOLDER      OUT_FOLDER must not exist yet; about 30 MB

Comes with the graphs of ml/results/ if the comparisons were run before.
"""
import csv
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True)         # fails if it is there: never mix with an older kit
    shutil.copytree(REPO / "ml", out / "ml", ignore=shutil.ignore_patterns("__pycache__", "vscode", "pack.py", "README.md", "requirements.txt", "chosen_model", "compare_varied.py"))
    shutil.copytree(REPO / "dataset", out / "dataset")
    shutil.copy(REPO / "ml/requirements.txt", out)
    shutil.copy(REPO / "ml/vscode/README.md", out)
    (out / ".vscode").mkdir()
    for f in ("launch.json", "extensions.json"):
        shutil.copy(REPO / "ml/vscode" / f, out / ".vscode")
    (out / "scripts/monitoring").mkdir(parents=True)
    shutil.copy(REPO / "scripts/monitoring/zgc_log.py", out / "scripts/monitoring")
    with open(REPO / "dataset/runs.csv", newline="") as f:
        sources = [r["source"] for r in csv.DictReader(f) if r["runtime"] == "java"]
    for s in sources:
        (out / s / "raw").mkdir(parents=True)
        shutil.copy(REPO / s / "raw/gc.log.gz", out / s / "raw")
    files = [p for p in out.rglob("*") if p.is_file()]
    print(f"{out}: {len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.0f} MB, cleanup logs of {len(sources)} runs")
