"""Migration step: place the recovered business rules into the modular monolith base
project. In the paper this runs inside the customized AWS Transform environment, which
is an external managed service and is NOT containerized in this repository. This module
is the boundary: your framework orchestrates and hands the grounding AST plus the fixed
context to AWS Transform; AWS Transform performs the guided translation; the produced
project is returned for evaluation.

Keep this boundary explicit in the paper to avoid a mismatch between the described
method and the released artifact.
"""
from __future__ import annotations


def migrate_to_base_project(ast: dict, context: dict, base_project: str,
                            out_dir: str) -> str:
    # TODO: invoke AWS Transform with (ast, context, base_project); return the path to
    # the produced modular monolith for the structural and behavioral evaluation.
    raise NotImplementedError("Wire run_aws_transform() and return the produced project path.")
