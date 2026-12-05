import pytest

from embeddings import DEFAULT_MODEL, FastEmbedLocal


@pytest.fixture(scope="module")
def emb():
    return FastEmbedLocal()


def test_single_embedding_dim(emb):
    v = emb.get_text_embedding("cocoa futures positioning")
    assert isinstance(v, list) and len(v) == 384


def test_batch_embeddings(emb):
    vs = emb._get_text_embeddings(["sugar", "cocoa", "palm oil"])
    assert len(vs) == 3 and all(len(v) == 384 for v in vs)


def test_query_matches_text(emb):
    assert emb.get_text_embedding("cocoa") == emb.get_query_embedding("cocoa")


def test_default_model():
    assert "bge-small" in DEFAULT_MODEL
