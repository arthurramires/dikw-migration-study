"""Experiment runner: loops the five configurations with K repetitions and writes a
results table aligned with the paper. Configuration 1 (Roslyn) is the reference;
configurations 2 to 5 are evaluated against it. Repetition with mean and dispersion is
required for the conclusion-validity argument, so K must be greater than 1 for the
generative configurations.

Fidelity is wired and runs as soon as each AST source produces output. Component
assertiveness, the structural measures (MoJoFM, a2a), and the behavioral measure depend
on the produced project and the references; wire pipeline.migrate first and provide the
gold files under data/gold. MoJoFM and a2a are deferred to validated implementations.
"""
from __future__ import annotations
import csv
import json
import os
import statistics
from pathlib import Path

from pipeline.configs import CONFIGS
from pipeline.context import load_context
from pipeline.ast_sources import get_ast
from evalkit import fidelity

K = int(os.environ.get("K_RUNS", "3"))
MODULE = os.environ.get("MODULE_PATH", "data/module")
CONTEXT_DIR = os.environ.get("CONTEXT_DIR", "data/context")
OUT = Path("out")
OUT.mkdir(exist_ok=True)


def _safe(fn, *a):
    try:
        return fn(*a), None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def main():
    context = load_context(CONTEXT_DIR)
    ref_cfg = next(c for c in CONFIGS if c.is_reference)
    reference_ast, err = _safe(get_ast, ref_cfg.ast_source, MODULE, context)
    if reference_ast is None:
        print("Reference AST unavailable:", err)
        print("Run the roslyn-extractor first, then re-run.")
        return
    (OUT / "ast_roslyn.json").write_text(json.dumps(reference_ast, indent=2))

    rows = []
    for cfg in CONFIGS:
        if cfg.is_reference:
            continue
        node_f1s = []
        for run in range(1, K + 1):
            ast, e = _safe(get_ast, cfg.ast_source, MODULE, context)
            row = {"config": cfg.id, "engine": cfg.engine, "run": run, "error": e or ""}
            if ast is not None:
                fid = fidelity(ast, reference_ast)
                row["fid_node_p"] = round(fid["nodes"].precision, 4)
                row["fid_node_r"] = round(fid["nodes"].recall, 4)
                row["fid_node_f1"] = round(fid["nodes"].f1, 4)
                row["fid_rel_f1"] = round(fid["relations"].f1, 4)
                node_f1s.append(fid["nodes"].f1)
            rows.append(row)
        if node_f1s:
            mean = round(statistics.mean(node_f1s), 4)
            sd = round(statistics.pstdev(node_f1s), 4) if len(node_f1s) > 1 else 0.0
            print(f"config {cfg.id} {cfg.engine}: node_f1 mean={mean} sd={sd} (k={len(node_f1s)})")

    cols = ["config", "engine", "run", "fid_node_p", "fid_node_r", "fid_node_f1",
            "fid_rel_f1", "error"]
    with (OUT / "results.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})
    print("wrote", OUT / "results.csv", "rows:", len(rows))


if __name__ == "__main__":
    main()
