#!/usr/bin/env bash
# Why did Gunicorn's first worker answer so slowly in the Python driver test (131 against 11 ms, LOG 2026-12-17)?
# Reproduces it on any Linux machine, without Kubernetes, and shows that wrk2 patch 0004 removes it.
#   bash scripts/checks/gunicorn-wait/run.sh OLD_WRK2 NEW_WRK2 PYTHON OUT
# OLD_WRK2: wrk2 built with patches 0000-0003 (as before), NEW_WRK2: with 0000-0004. PYTHON: a Python 3.14 with
# gunicorn==27.0.1 installed. OUT: the results folder.
#
# The app of the Gunicorn check (scripts/checks/python-gunicorn/worker_probe.py, 150 MiB per worker, about 10 ms of CPU per
# request), 30 requests/s over 6 connections, as in the driver test. Three tests:
#   old         old wrk2: 1 worker for 20 s, then TTIN (2 workers) for 20 s, then TTOU (the first worker leaves) for 20 s
#   old-fresh   old wrk2: TTIN and TTOU first, then a fresh 20 s load on the worker that TTIN added
#   new         as "old", with the new wrk2
# During "old", the first worker's system calls are traced for 1.5 s (strace, if installed).
set -euo pipefail
[ $# -eq 4 ] || { sed -n '2,15p' "$0" >&2; exit 2; }
old=$1 new=$2 python=$3 out=$4
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
app=$here/../python-gunicorn
mkdir -p "$out"
port=18000

start_gunicorn() {  # $1: log name
  HOLD_MIB=150 PYTHONDONTWRITEBYTECODE=1 "$python" -m gunicorn --chdir "$app" --bind 127.0.0.1:$port --workers 1 \
    --worker-class sync --no-control-socket worker_probe:app > "$out/$1_gunicorn.log" 2>&1 &
  master=$!
  for _ in $(seq 1 100); do curl -sf -o /dev/null "http://127.0.0.1:$port/" && return; sleep 0.1; done
  echo "gunicorn did not start" >&2; exit 1
}
load() {  # $1: wrk2, $2: seconds, $3: name
  "$1" --threads 1 --connections 6 --rate 30 --duration "$2s" --u_latency --log "$out/$3_requests.csv" \
    "http://127.0.0.1:$port/" > "$out/$3_wrk2.txt" 2>&1
}
stop_gunicorn() { kill "$master"; wait "$master" 2>/dev/null || true; }

for test in old new; do
  [ $test = old ] && wrk2=$old || wrk2=$new
  echo "test $test"
  start_gunicorn $test
  first=$(pgrep -P "$master")
  load "$wrk2" 60 $test & loader=$!
  if [ $test = old ] && command -v strace > /dev/null; then
    sleep 10
    timeout -s INT 1.5 strace -tt -T -p "$first" -o "$out/old_first_worker_strace.txt" || true
    sleep 8.5
  else
    sleep 20
  fi
  kill -TTIN "$master"; sleep 20
  kill -TTOU "$master"; wait $loader
  stop_gunicorn
  gzip -f "$out/${test}_requests.csv"
done

echo "test old-fresh"
start_gunicorn old-fresh
kill -TTIN "$master"; sleep 3; kill -TTOU "$master"; sleep 3
echo "workers now: $(pgrep -P "$master" | tr '\n' ' ')(the one TTIN added)" >> "$out/old-fresh_gunicorn.log"
load "$old" 20 old-fresh
stop_gunicorn
gzip -f "$out/old-fresh_requests.csv"

"$python" -c 'import gunicorn, sys; print("Python", sys.version.split()[0], "gunicorn", gunicorn.__version__)' > "$out/versions.txt"
python3 "$here/summarize.py" "$out"
