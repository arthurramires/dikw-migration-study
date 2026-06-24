"""Component assertiveness: macro precision and F1 of the function-to-module
assignment produced by the pipeline against a human-defined reference assignment
derived from the module specification and the base-project boundaries."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ComponentScore:
    macro_precision: float
    macro_f1: float
    accuracy: float
    per_module: dict


def component_assertiveness(predicted: dict, reference: dict) -> ComponentScore:
    funcs = list(reference)
    modules = set(reference.values()) | {predicted.get(f) for f in funcs}
    modules.discard(None)
    per = {}
    for m in modules:
        tp = sum(1 for f in funcs if reference[f] == m and predicted.get(f) == m)
        fp = sum(1 for f in funcs if reference[f] != m and predicted.get(f) == m)
        fn = sum(1 for f in funcs if reference[f] == m and predicted.get(f) != m)
        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
        per[m] = {"precision": p, "recall": r, "f1": f1, "support": tp + fn}
    n = len(per) or 1
    macro_p = sum(d["precision"] for d in per.values()) / n
    macro_f1 = sum(d["f1"] for d in per.values()) / n
    acc = (sum(1 for f in funcs if predicted.get(f) == reference[f]) / len(funcs)
           if funcs else 0.0)
    return ComponentScore(macro_p, macro_f1, acc, per)
