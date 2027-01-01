"""The four heap need formulas of the project, in the order they were made, so that they can be compared (ml/compare_formulas.py).

Each has need(live, garbage, app_cpu, cpu_limit) in MiB and to_limit(need), like ml/heap_need.py, which holds the one in use. To try your own, add it to FORMULAS.
L data in use (MiB), g garbage rate (MiB/s), S CPU the app leaves free (CPUs). `made_from` says which measured situations were known when it was chosen:
only the others are a real test of it.
"""
from dataclasses import dataclass
from typing import Callable

import numpy as np

import heap_need as now


@dataclass
class Formula:
    text: str
    need: Callable
    to_limit: Callable
    made_from: tuple        # values of `measured` in formula_tests.csv


def free_cpu(app_cpu, cpu_limit):
    """S, counted as at least 10% of the pod's CPUs, as in heap_need.py. D-020 had no such floor, without which its need grows without end on a full pod."""
    return np.maximum(cpu_limit - app_cpu, now.S_FLOOR * np.asarray(cpu_limit, float))


def need_1(live, garbage, app_cpu, cpu_limit):
    return live * (1 + np.maximum(garbage, 0) * 29.6e-6 / (0.035 * free_cpu(app_cpu, cpu_limit)))


def need_2(live, garbage, app_cpu, cpu_limit):
    return live + np.maximum(garbage, 0) * (now.C0 + now.C1 * live) / (now.X * free_cpu(app_cpu, cpu_limit))


def need_3(live, garbage, app_cpu, cpu_limit):
    share = np.where(np.asarray(cpu_limit, float) < 1, 0.01, now.X)
    return live + np.maximum(garbage, 0) * np.maximum(now.T, (now.C0 + now.C1 * live) / (share * free_cpu(app_cpu, cpu_limit)))


FORMULAS = {
    "1: first (D-020)": Formula("L x (1 + g x 29.6 us / (3.5% x S)),  limit = need / 0.9", need_1, lambda n: n / 0.9, ("December",)),
    "2: fixed cost added (D-026)": Formula("L + g x (C0 + C1 x L) / (2.93% x S)", need_2, now.to_limit, ("December", "December, study apps")),
    "3: small-pod rule (D-028, dropped)": Formula("as 4, but 1% instead of 2.93% in pods under 1 CPU", need_3, now.to_limit, ("December", "December, study apps", "test 1")),
    "4: in use now (D-028)": Formula("L + g x max(0.15 s, (C0 + C1 x L) / (2.93% x S))", now.need, now.to_limit, ("December", "December, study apps", "test 1", "test 2")),
}
IN_USE = "4: in use now (D-028)"
