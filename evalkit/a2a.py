"""a2a architecture-to-architecture distance (Garcia et al., ASE 2013).

As with MoJoFM, a2a should be computed with an implementation validated against the
authors' tooling (ARCADE) rather than reimplemented from memory. Interface only.
Partitions map element_id -> cluster_id.
"""
from __future__ import annotations


def a2a(produced_partition: dict, reference_partition: dict) -> float:
    raise NotImplementedError(
        "Wire a2a to a validated implementation (e.g., ARCADE) before reporting results.")
