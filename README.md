# DIKW Migration Framework (operational skeleton)

Runnable backbone for the migration pipeline and its three-pillar evaluation. It
operationalizes the methodology already defined in the paper. It does not invent the
agent logic or the AWS Transform internals; those are explicit plug-in points.

## Boundary (read first)
Your framework orchestrates and the evaluators run in containers. AWS Transform is an
external managed service and is NOT containerized here: the pipeline hands it the
grounding AST plus the fixed context and collects the produced modular monolith for
evaluation. Keep this boundary explicit in the paper so the described method matches
the released artifact.

## Components
- `evalkit/` three-pillar evaluation, dependency-free and unit-tested.
  - `fidelity.py` extraction fidelity: P/R/F1 of nodes and relations vs the Roslyn
    reference, with type plus qualified-identifier matching (REAL).
  - `component.py` component assertiveness: macro precision and F1 of the
    function-to-module assignment vs a human-defined reference (REAL).
  - `behavioral.py` behavioral equivalence on executable outputs, Computational
    Accuracy criterion (REAL; assumes real execution, see note below).
  - `mojo.py`, `a2a.py` structural measures: interfaces only, deferred to validated
    implementations to avoid shipping a from-memory metric.
- `pipeline/` configuration matrix, fixed-context loader, AST-source adapters, and the
  AWS Transform migration boundary.
- `roslyn-extractor/` deterministic .NET extractor that emits the reference AST (REAL).
- `run_experiment.py` loops the five configurations with K repetitions and writes
  `out/results.csv`, reporting mean and dispersion for the conclusion-validity argument.

## Shared AST schema (every source must emit this)
```
{ "nodes":     [ { "id": "...", "type": "...", "qualified_name": "..." } ],
  "relations": [ { "src": "...", "dst": "...", "type": "..." } ] }
```

## Configuration matrix
| # | Strategy | Engine | AST source | wiring |
|---|----------|--------|-----------|--------|
| 1 | Deterministic (reference) | Microsoft Roslyn | roslyn | REAL |
| 2 | Generative, frontier (cloud) | Claude Opus | claude-opus | fill Anthropic call |
| 3 | Generative, efficient (cloud) | Claude Sonnet | claude-sonnet | fill Anthropic call |
| 4 | Generative, open (local) | DeepSeek (Ollama) | deepseek-ollama | REAL via Ollama |
| 5 | Local agentic refinement | DeepSeek in-IDE | deepseek-ide | load IDE artifact |

## Run
1. `cp .env.example .env` and set values (model tag, API key, paths).
2. Reference AST: `docker compose run --rm roslyn /data/module /out/ast_roslyn.json`
3. Local model: `docker compose up -d ollama` then
   `docker compose exec ollama ollama pull deepseek-coder:6.7b`
4. Experiment: `docker compose run --rm orchestrator`
5. Read `out/results.csv`; it feeds the Results table of the paper.

Local quickstart without Docker: `python -m tests.test_evalkit` then
`python run_experiment.py` (after producing `out/ast_roslyn.json`).

## Plug-in points still needed
- `pipeline/migrate.py` the AWS Transform invocation (depends on the agent topology).
- `pipeline/ast_sources.py` the Anthropic call for configs 2 and 3.
- `evalkit/mojo.py`, `evalkit/a2a.py` validated MoJoFM and a2a before reporting numbers.
- `data/gold/` the human-defined component reference and the intended decomposition.

## Notes that map to the paper
- The fixed context is loaded once and passed to every adapter, so the AST source is
  the only manipulated factor (internal validity).
- K must be greater than 1 for the generative configurations, with mean and dispersion
  reported (conclusion validity).
- `behavioral.py` assumes real, automated execution with defined inputs and outputs. If
  the behavioral check is by inspection, rename it to a functional correctness check in
  the paper and do not name Computational Accuracy.
