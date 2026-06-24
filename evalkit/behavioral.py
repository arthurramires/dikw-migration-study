"""Behavioral equivalence on executable outputs, following the Computational Accuracy
criterion: the proportion of inputs for which the legacy and the migrated module
produce equivalent outputs.

This assumes real, automated execution with defined inputs and outputs. If the
behavioral check is performed by inspection or static analysis, report it as a
functional correctness check and do not name it Computational Accuracy.
"""
from __future__ import annotations


def _norm(x) -> str:
    return "\n".join(line.rstrip() for line in str(x).strip().splitlines())


def computational_accuracy(legacy_outputs: dict, migrated_outputs: dict) -> dict:
    ids = set(legacy_outputs) & set(migrated_outputs)
    missing = sorted(set(legacy_outputs) ^ set(migrated_outputs))
    if not ids:
        return {"ca": 0.0, "matched": 0, "total": 0, "missing": missing}
    eq = sum(1 for i in ids if _norm(legacy_outputs[i]) == _norm(migrated_outputs[i]))
    return {"ca": eq / len(ids), "matched": eq, "total": len(ids), "missing": missing}
