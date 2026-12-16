#!/usr/bin/env bash
# Send requests at a fixed rate with wrk2, the way every run of this project does it (D-017). No sudo.
#   bash scripts/loadgen/load.sh URL RATE SECONDS CONNECTIONS OUT
#   bash scripts/loadgen/load.sh http://10.244.0.9:8080/ 1000 600 50 experiments/results/<run>/load
#
# Writes:
#   OUT.txt              wrk2's own report, and what wrk2 itself cost in CPU and memory
#   OUT_requests.csv.gz  one line per request: when it was due, sent and answered (Unix time in microseconds), HTTP status
#   OUT_1s.csv           one row per second, made from that by per_second.py
#
# wrk2 runs on the laptop itself, not in a pod, on efficiency cores 16 to 19 (they share one cache). WRK2_CPUS changes that.
# Its own report leaves out the first 10 s; the two CSV files contain everything.
# Use at most RATE connections, so that each one sends at least once a second.
set -euo pipefail
[ $# -eq 5 ] || { sed -n '2,15p' "$0" >&2; exit 2; }
url=$1 rate=$2 seconds=$3 connections=$4 out=$5
here=$(dirname "${BASH_SOURCE[0]}")
wrk2=${WRK2:-$HOME/.local/bin/wrk2}
[ -x "$wrk2" ] || { echo "ERROR: $wrk2 is missing; run scripts/loadgen/build.sh" >&2; exit 1; }
[ "$connections" -le "$rate" ] || { echo "ERROR: use at most $rate connections for $rate requests per second" >&2; exit 2; }

/usr/bin/time -a -o "$out.txt" -f "wrk2 itself: %U s user, %S s system, %e s elapsed, %M KiB at most" \
  taskset -c "${WRK2_CPUS:-16-19}" \
  "$wrk2" --threads 1 --connections "$connections" --rate "$rate" --duration "${seconds}s" \
          --u_latency --log "${out}_requests.csv" "$url" > "$out.txt"
gzip -f "${out}_requests.csv"
python3 "$here/per_second.py" "${out}_requests.csv.gz" "${out}_1s.csv"
