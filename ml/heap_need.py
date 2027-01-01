"""Java's heap need (D-026, corrected by D-028): the smallest amount of heap that keeps the app fast.

    heap need  = L + g x max(T, cost(L) / (x x S))    cost(L) = C0 + C1 x L, the CPU time of one cleanup
    heap limit = (heap need + GAP) / (1 - SHARE)      ZGC starts a cleanup this far before the heap is full

In words: besides the data in use, the heap needs room for some seconds of garbage: always at least T seconds' worth, and enough that cleanups take at most the share x
of the free CPU. With less than T seconds' worth ZGC starts the next cleanup the moment the last one ends. Part of the room is never free (half-empty memory blocks, garbage
made while a cleanup runs), so the real time between cleanups is shorter than T.
L data in use (MiB), g garbage rate (MiB/s), S CPU the app leaves free (CPUs). C0, C1, X, GAP and SHARE come from scripts/checks/java-heap-need/refit.py
(experiments/results/2026-12-31_heap-need-refit/), T from correct.py there (experiments/results/2027-01-01_heap-need-corrected/), which also shows how often the
formula is right in the 25 situations measured. C0 and C1 depend on the processor and the JDK.
"""
import numpy as np

C0 = 2.08e-3        # CPU seconds per cleanup, whatever the data in use
C1 = 19.1e-6        # CPU seconds per cleanup for each MiB of data in use
T = 0.15            # the heap always has room for the garbage of this many seconds
X = 0.0293          # share of the free CPU the cleanups may use
GAP, SHARE = 31.7, 0.0496    # a cleanup starts at limit - (GAP + SHARE x limit), in MiB
S_FLOOR = 0.10      # the free CPU counts as at least this share of the pod's CPUs: without it the need grows without end


def need(live, garbage, app_cpu, cpu_limit):
    """Heap need in MiB. All inputs can be arrays. app_cpu is the pod's CPU use without the cleanup threads."""
    cpu_limit = np.asarray(cpu_limit, float)
    free = np.maximum(cpu_limit - app_cpu, S_FLOOR * cpu_limit)
    between = (C0 + C1 * live) / (X * free)
    return live + np.maximum(garbage, 0) * np.maximum(T, between)


def to_limit(heap_need):
    """The SoftMaxHeapSize (MiB) that gives an app this much heap before a cleanup starts."""
    return (heap_need + GAP) / (1 - SHARE)
