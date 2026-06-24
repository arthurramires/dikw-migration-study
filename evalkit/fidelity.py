"""Extraction fidelity: P/R/F1 of a generated AST against the Roslyn reference.

Implements the Measurement Procedures of the paper: a generated node matches a
reference node when both share node type and qualified identifier, normalized for
casing and overload signature. Computed separately for nodes and relations, since a
configuration can recover entities while missing the dependencies among them.
"""
from __future__ import annotations
import re
from dataclasses import dataclass


def _norm(name) -> str:
    return re.sub(r"\s+", "", str(name).strip().lower())


def node_key(n: dict):
    return (str(n.get("type", "")).lower(),
            _norm(n.get("qualified_name", n.get("id", ""))))


def relation_key(r: dict):
    return (_norm(r.get("src", "")), _norm(r.get("dst", "")),
            str(r.get("type", "")).lower())


@dataclass
class PRF:
    precision: float
    recall: float
    f1: float
    tp: int
    gen: int
    ref: int


def _prf(gen_set, ref_set) -> PRF:
    tp = len(gen_set & ref_set)
    p = tp / len(gen_set) if gen_set else 0.0
    r = tp / len(ref_set) if ref_set else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
    return PRF(p, r, f1, tp, len(gen_set), len(ref_set))


def fidelity(generated: dict, reference: dict) -> dict:
    gn = {node_key(n) for n in generated.get("nodes", [])}
    rn = {node_key(n) for n in reference.get("nodes", [])}
    gr = {relation_key(r) for r in generated.get("relations", [])}
    rr = {relation_key(r) for r in reference.get("relations", [])}
    return {"nodes": _prf(gn, rn), "relations": _prf(gr, rr)}
