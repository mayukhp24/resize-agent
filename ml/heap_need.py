"""Java's heap need (D-026, replaces D-020's formula): the smallest amount of heap that keeps the app fast.

    heap need  = L + g x cost(L) / (x x S)          cost(L) = C0 + C1 x L, the CPU time of one cleanup
    heap limit = (heap need + GAP) / (1 - SHARE)    ZGC starts a cleanup this far before the heap is full

L data in use (MiB), g garbage rate (MiB/s), S CPU the app leaves free (CPUs). The numbers come from
scripts/checks/java-heap-need/refit.py (experiments/results/2026-12-31_heap-need-refit/summary.md). C0 and C1 depend on the processor and the JDK.
"""
import numpy as np

C0 = 2.08e-3        # CPU seconds per cleanup, whatever the data in use
C1 = 19.1e-6        # CPU seconds per cleanup for each MiB of data in use
X = 0.0293          # share of the free CPU the cleanups may use
GAP, SHARE = 31.7, 0.0496    # a cleanup starts at limit - (GAP + SHARE x limit), in MiB
S_FLOOR = 0.10      # the free CPU counts as at least this share of the pod's CPUs: without it the need grows without end


def need(live, garbage, app_cpu, cpu_limit):
    """Heap need in MiB. All inputs can be arrays. app_cpu is the pod's CPU use without the cleanup threads."""
    free = np.maximum(np.asarray(cpu_limit) - app_cpu, S_FLOOR * np.asarray(cpu_limit))
    return live + np.maximum(garbage, 0) * (C0 + C1 * live) / (X * free)


def to_limit(heap_need):
    """The SoftMaxHeapSize (MiB) that gives an app this much heap before a cleanup starts."""
    return (heap_need + GAP) / (1 - SHARE)
