"""MoJoFM (Wen and Tzerpos, IWPC 2004).

A from-scratch reimplementation of MoJoFM risks diverging from the canonical tool,
which would weaken the rigor of the reported numbers. This module exposes the
interface and defers the computation to a validated implementation. Before producing
paper numbers, wire this to the canonical MoJo tool or a port verified against it.
Partitions map element_id -> cluster_id.
"""
from __future__ import annotations


def mojofm(produced_partition: dict, reference_partition: dict) -> float:
    raise NotImplementedError(
        "Wire MoJoFM to a validated implementation before reporting results.")
