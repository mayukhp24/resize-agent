#!/usr/bin/env bash
# Deciding run for the heap need formula (docs/LOG.md 2026-12-17): three candidates, each with its numbers fixed in decide.py before the run, on four
# app versions none of them was chosen on. Run WITHOUT sudo, speed limit 65, other apps closed:  bash scripts/checks/java-heap-need/decide.sh   (about 95 minutes)
# Versions (checked in a short try at speed 65; 2.5 MiB of garbage per request crashed the pod, so 1.75 MiB is used):
#   data-375      375 MiB of data, 2 CPUs
#   garbage-1.75  1.75 MiB of garbage per request, 2 CPUs
#   cpus-1.75     1.75 CPUs
#   mixed         400 MiB of data, 1.25 MiB of garbage and 1.75 CPUs together
set -euo pipefail
here=$(dirname "${BASH_SOURCE[0]}")
VERSIONS="data-375 garbage-1.75 cpus-1.75 mixed" SUMMARY=decide.py \
  bash "$here/run.sh" "${1:-$(cd "$here/../../.." && pwd)/experiments/results/$(date +%F)_java-heap-need-decide}"
