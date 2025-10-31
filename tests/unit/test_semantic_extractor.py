import sys
import types
import importlib


class FakeSentenceTransformer:
    """
    Lightweight stand-in for sentence_transformers.SentenceTransformer
    returning simple keyword-based embeddings for deterministic tests.
    Vector: [has_marcus, has_philosophy_or_stoic, has_emperor]
    """

    def __init__(self, model_name: str):
        self.model_name = model_name

    def encode(self, texts, batch_size: int = 32, convert_to_numpy: bool = True):
        def embed_one(t: str):
            text = (t or "").lower()
            v0 = 1.0 if "marcus" in text else 0.0
            v1 = 1.0 if ("philosophy" in text or "stoic" in text) else 0.0
            v2 = 1.0 if "emperor" in text else 0.0
            # Avoid zero vector to prevent division by zero in cosine
            if v0 == 0.0 and v1 == 0.0 and v2 == 0.0:
                v1 = 1.0
            return [v0, v1, v2]

        if isinstance(texts, (list, tuple)):
            return [embed_one(t) for t in texts]
        return embed_one(texts)


def install_fake_sentence_transformers_module():
    """Inject a fake 'sentence_transformers' module into sys.modules."""
    mod = types.ModuleType("sentence_transformers")
    mod.SentenceTransformer = FakeSentenceTransformer
    sys.modules["sentence_transformers"] = mod


def test_search_similar_chunks_filters_and_orders():
    # Install fake dependency before importing the module under test
    install_fake_sentence_transformers_module()

    # Import after injection so the module resolves the fake
    se = importlib.import_module("extraction.extractors.semantic_extractor")
    importlib.reload(se)

    from extraction.config import ExtractionConfig
    from extraction.processors.chunker import TextChunk

    config = ExtractionConfig(semantic_similarity_threshold=0.70, min_confidence_score=0.0)
    extractor = se.SemanticExtractor(config)

    # Build deterministic chunks
    chunks = [
        TextChunk(
            text="Marcus was emperor of Rome.",
            start_pos=0,
            end_pos=26,
            chunk_id=1,
            token_count=5,
            sentence_count=1,
        ),
        TextChunk(
            text="Marcus wrote about virtue.",
            start_pos=27,
            end_pos=53,
            chunk_id=2,
            token_count=5,
            sentence_count=1,
        ),
        TextChunk(
            text="Stoic philosophy explores ethics.",
            start_pos=54,
            end_pos=85,
            chunk_id=3,
            token_count=5,
            sentence_count=1,
        ),
    ]

    results = extractor.search_similar_chunks(chunks, query="Marcus emperor")

    # Expect the first two to be above ~0.70 similarity and ordered by score
    assert len(results) >= 2
    assert results[0].score >= results[1].score
    assert all(r.score >= 0.70 for r in results[:2])


def test_extract_end_to_end_without_nltk():
    # Install fake dependency before importing the module under test
    install_fake_sentence_transformers_module()

    # Import after injection
    se = importlib.import_module("extraction.extractors.semantic_extractor")
    importlib.reload(se)

    # Monkeypatch sent_tokenize used by chunker to avoid NLTK downloads
    import extraction.processors.chunker as chunker_mod
    chunker_mod.sent_tokenize = lambda txt: [s.strip() for s in txt.split(".") if s.strip()]

    from extraction.config import ExtractionConfig

    config = ExtractionConfig(
        semantic_similarity_threshold=0.70,
        min_confidence_score=0.0,
        chunk_size=64,
        chunk_overlap=0,
        min_chunk_length=1,
        require_entity_match=False,
    )
    extractor = se.SemanticExtractor(config)

    text = (
        "Marcus was emperor of Rome. "
        "This sentence is filler and unrelated. "
        "Stoic philosophy is influential."
    )

    results = extractor.extract(text, query="Marcus emperor")

    assert len(results) >= 1
    assert any("Marcus" in r.text for r in results)

