"""Local, zero-cost embeddings via fastembed (ONNX, no torch, no API key).
Wraps a fastembed TextEmbedding model as a LlamaIndex BaseEmbedding."""
from typing import Any, List

from fastembed import TextEmbedding
from llama_index.core.embeddings import BaseEmbedding
from pydantic import PrivateAttr

DEFAULT_MODEL = "BAAI/bge-small-en-v1.5"  # 384-dim, small, CPU-friendly


class FastEmbedLocal(BaseEmbedding):
    _model: Any = PrivateAttr()

    def __init__(self, model_name: str = DEFAULT_MODEL, **kwargs: Any):
        super().__init__(model_name=model_name, **kwargs)
        self._model = TextEmbedding(model_name=model_name)

    def _embed_one(self, text: str) -> List[float]:
        return list(self._model.embed([text]))[0].tolist()

    def _get_text_embedding(self, text: str) -> List[float]:
        return self._embed_one(text)

    def _get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        return [v.tolist() for v in self._model.embed(texts)]

    def _get_query_embedding(self, query: str) -> List[float]:
        return self._embed_one(query)

    async def _aget_query_embedding(self, query: str) -> List[float]:
        return self._get_query_embedding(query)

    async def _aget_text_embedding(self, text: str) -> List[float]:
        return self._get_text_embedding(text)
