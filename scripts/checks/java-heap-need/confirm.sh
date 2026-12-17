#!/usr/bin/env bash
# Confirmation run for formula 3 (docs/LOG.md 2026-12-17): app versions it wasn't found on, with k and x fixed in confirm.py before the run.
# Run WITHOUT sudo, speed limit 65, other apps closed:  bash scripts/checks/java-heap-need/confirm.sh   (about 95 minutes)
# Versions (chosen in a short try at speed 65 so that none is overloaded at a large heap; a 1-CPU version stayed slow at every heap size and is left out):
#   data-450           450 MiB of data, 2 CPUs
#   garbage-1.5        1.5 MiB of garbage per request, 2 CPUs
#   data-450-cpus-1.5  450 MiB of data and 1.5 CPUs together
#   base               the first version of 2026-12-17 again, to see that its sweet spot repeats (that run had Firefox open)
set -euo pipefail
here=$(dirname "${BASH_SOURCE[0]}")
VERSIONS="data-450 garbage-1.5 data-450-cpus-1.5 base" SUMMARY=confirm.py \
  bash "$here/run.sh" "${1:-$(cd "$here/../../.." && pwd)/experiments/results/$(date +%F)_java-heap-need-confirm}"
