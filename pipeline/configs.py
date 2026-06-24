"""The five experimental configurations of the paper (Table 1). The only manipulated
factor is the AST source; the fixed context is shared by all configurations."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    id: int
    name: str
    strategy: str
    engine: str
    ast_source: str        # key dispatched in pipeline.ast_sources
    is_reference: bool = False


CONFIGS = [
    Config(1, "Deterministic (reference)", "deterministic", "Microsoft Roslyn",
           "roslyn", True),
    Config(2, "Generative, frontier (cloud)", "generative", "Claude Opus",
           "claude-opus"),
    Config(3, "Generative, efficient (cloud)", "generative", "Claude Sonnet",
           "claude-sonnet"),
    Config(4, "Generative, open (local)", "generative", "DeepSeek (Ollama)",
           "deepseek-ollama"),
    Config(5, "Local agentic refinement", "agentic", "DeepSeek in-IDE",
           "deepseek-ide"),
]
