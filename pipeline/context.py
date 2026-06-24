"""Loads the fixed context shared by all configurations: the extracted documentation
and execution flows. This context must be byte-identical across configurations; only
the AST source varies. Centralizing it here makes that invariant auditable."""
from pathlib import Path


def load_context(context_dir: str) -> dict:
    d = Path(context_dir)
    docs = d / "documentation.md"
    flows = d / "flows.md"
    return {
        "documentation": docs.read_text(encoding="utf-8") if docs.exists() else "",
        "flows": flows.read_text(encoding="utf-8") if flows.exists() else "",
    }
