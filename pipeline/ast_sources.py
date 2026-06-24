"""Adapters that produce the grounding AST for each configuration. The fixed context
is passed to every adapter so that the AST source is the only manipulated factor.

Wiring status:
  roslyn          -> .NET extractor output (REAL, deterministic). Run the extractor
                     first; this reads its JSON.
  claude-*        -> Anthropic API. Fill in the call with your prompt and key.
  deepseek-ollama -> local Ollama HTTP (mostly REAL; confirm the model tag).
  deepseek-ide    -> artifact produced by the in-IDE agentic session (manual step).

All adapters must emit the SAME schema as the Roslyn extractor:
  {"nodes": [{"id","type","qualified_name"}], "relations": [{"src","dst","type"}]}
"""
from __future__ import annotations
import json
import os
from pathlib import Path


def _read_json(path: str) -> dict:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"{p} not found; produce it before evaluating.")
    return json.loads(p.read_text(encoding="utf-8"))


def _roslyn(module_path: str, context: dict) -> dict:
    return _read_json(os.environ.get("ROSLYN_OUT", "out/ast_roslyn.json"))


def _deepseek_ide(module_path: str, context: dict) -> dict:
    return _read_json(os.environ.get("IDE_AST", "out/ast_deepseek_ide.json"))


def _build_ast_prompt(module_path: str, context: dict) -> str:
    src = "\n\n".join(
        f"' FILE {f}\n" + Path(f).read_text(encoding="utf-8", errors="replace")
        for f in sorted(Path(module_path).rglob("*.vb")))
    return ("Extract the AST of the VB.NET module below. Return JSON only, with keys "
            "'nodes' and 'relations'. nodes: [{id,type,qualified_name}]. relations: "
            "[{src,dst,type}]. Use the documentation and flows as context but extract "
            "structure only from the source.\n"
            f"DOCUMENTATION:\n{context.get('documentation','')}\n"
            f"FLOWS:\n{context.get('flows','')}\nSOURCE:\n{src}")


def _ollama(module_path: str, context: dict) -> dict:
    import requests
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    model = os.environ.get("DEEPSEEK_MODEL", "deepseek-coder:6.7b")
    prompt = _build_ast_prompt(module_path, context)
    resp = requests.post(f"{host}/api/generate",
                         json={"model": model, "prompt": prompt, "stream": False,
                               "format": "json",
                               "options": {"temperature": 0}}, timeout=900)
    resp.raise_for_status()
    return json.loads(resp.json()["response"])


def _anthropic(model: str):
    def fn(module_path: str, context: dict) -> dict:
        # TODO: send _build_ast_prompt(module_path, context) to the Anthropic API with
        # this model and parse the JSON reply into the shared schema.
        raise NotImplementedError(f"Wire the Anthropic AST source (model={model}).")
    return fn


_DISPATCH = {
    "roslyn": _roslyn,
    "claude-opus": _anthropic("claude-opus-4-8"),
    "claude-sonnet": _anthropic("claude-sonnet-4-6"),
    "deepseek-ollama": _ollama,
    "deepseek-ide": _deepseek_ide,
}


def get_ast(source: str, module_path: str, context: dict) -> dict:
    if source not in _DISPATCH:
        raise KeyError(f"unknown AST source: {source}")
    return _DISPATCH[source](module_path, context)
