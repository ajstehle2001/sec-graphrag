"""Load .env and wire LlamaIndex to Anthropic (LLM) + local fastembed."""
import os

from llama_index.core import Settings
from llama_index.llms.anthropic import Anthropic

from embeddings import FastEmbedLocal


def load_env(path: str = ".env") -> None:
    if os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def configure() -> None:
    load_env()
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key or key.startswith("sk-ant-..."):
        raise RuntimeError("Set a real ANTHROPIC_API_KEY in .env")
    model = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5")
    Settings.llm = Anthropic(model=model, api_key=key, max_tokens=1024)
    Settings.embed_model = FastEmbedLocal()
