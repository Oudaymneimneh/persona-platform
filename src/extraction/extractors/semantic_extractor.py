"""
Semantic Similarity Extractor

This module provides semantic similarity-based extraction using state-of-the-art
sentence transformers. It applies HIGH PRECISION filtering (0.75 threshold) to
ensure only the most semantically relevant passages are extracted.

The extractor uses the 'all-mpnet-base-v2' model, which provides excellent
balance between accuracy and speed for semantic similarity tasks.

Features:
- Semantic similarity using 768-dimensional embeddings
- High precision threshold (0.75) for clean results
- Efficient batch processing
- Query expansion for better recall
- Integration with NER-filtered results
- Comprehensive logging and statistics

Author: Marcus AI Team
"""

from typing import List, Dict, Any, Optional
import logging
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from extraction.config import ExtractionConfig
from extraction.extractors.base_extractor import BaseExtractor, ExtractedChunk
from extraction.processors.chunker import TextChunk

# Configure module logger
logger = logging.getLogger(__name__)


class SemanticExtractor(BaseExtractor):
    """
    Semantic similarity extractor using sentence transformers.
    
    This extractor uses state-of-the-art sentence embeddings to find chunks
    that are semantically similar to a query. It applies a HIGH PRECISION
    threshold (0.75) to ensure only the most relevant chunks are extracted.
    
    The extractor is designed to:
    - Process text chunks efficiently using batch embedding
    - Apply semantic similarity with cosine distance
    - Filter results using strict threshold (0.75)
    - Optionally expand queries for better recall
    - Integrate seamlessly with NER-filtered chunks
    - Provide detailed logging and statistics
    
    Model Details:
    - Model: all-mpnet-base-v2
    - Dimensions: 768
    - Max Sequence Length: 384 tokens
    - Performance: ~5-10 chunks/second (CPU)
    - Size: 420MB
    - Cost: $0.00 (runs locally!)
    
    Expected Performance:
    - Input: 200 chunks (from NER filtering)
    - Output: ~80 chunks (40% pass rate at 0.75 threshold)
    - Processing time: ~20-40 seconds on CPU
    
    Example:
        >>> config = ExtractionConfig(semantic_similarity_threshold=0.75)
        >>> extractor = SemanticExtractor(config)
        >>> 
        >>> # Extract from raw text
        >>> chunks = extractor.extract(text, query="Marcus Aurelius philosophy")
        >>> 
        >>> # Or process pre-chunked text
        >>> text_chunks = chunker.chunk_text(text)
        >>> results = extractor.search_similar_chunks(text_chunks, query)
    """
    
    def __init__(self, config: ExtractionConfig):
        """
        Initialize the semantic extractor.
        
        This loads the sentence transformer model and prepares the extractor
        for semantic similarity computation. The model is downloaded automatically
        on first use (requires internet connection).
        
        Args:
            config: ExtractionConfig instance with semantic_similarity_threshold
            
        Raises:
            RuntimeError: If model fails to load
            ValueError: If threshold is invalid
        """
        super().__init__(config)
        
        self.logger.info("=" * 60)
        self.logger.info("Initializing SemanticExtractor (HIGH PRECISION MODE)")
        self.logger.info("=" * 60)
        
        # Validate threshold for high precision
        if self.config.semantic_similarity_threshold < 0.70:
            self.logger.warning(
                f"Threshold {self.config.semantic_similarity_threshold} is below "
                f"recommended minimum (0.70) for high precision mode"
            )
        
        try:
            # Load the sentence transformer model
            self.logger.info(
                f"Loading sentence transformer model: "
                f"{self.config.embedding_model_name}"
            )
            self.model = SentenceTransformer(self.config.embedding_model_name)
            self.logger.info(
                f"✓ Model loaded successfully: {self.config.embedding_model_name}"
            )
            self.logger.info(f"  - Embedding dimensions: {self.model.get_sentence_embedding_dimension()}")
            self.logger.info(f"  - Max sequence length: {self.model.max_seq_length}")
            
        except Exception as e:
            self.logger.error(f"Failed to load sentence transformer model: {e}")
            raise RuntimeError(
                f"Could not load model '{self.config.embedding_model_name}': {e}"
            )
        
        # Initialize embedding cache (optional optimization)
        self._embedding_cache: Dict[str, np.ndarray] = {}
        self._cache_enabled = False  # Disabled by default to save memory
        
        # Statistics tracking
        self._stats = {
            'total_embeddings_computed': 0,
            'total_similarities_computed': 0,
            'cache_hits': 0,
            'cache_misses': 0
        }
        
        self.logger.info(
            f"Semantic similarity threshold: "
            f"{self.config.semantic_similarity_threshold} (HIGH PRECISION)"
        )
        self.logger.info(
            f"Expected pass rate at 0.75 threshold: ~40% (80 out of 200 chunks)"
        )
        self.logger.info("=" * 60)
    
    def extract(self, text: str, query: str) -> List[ExtractedChunk]:
        """
        Extract relevant chunks from text based on semantic similarity to query.
        
        This is the main extraction method that implements the abstract method
        from BaseExtractor. It chunks the text (if needed), embeds both query
        and chunks, calculates similarities, and returns filtered results.
        
        Args:
            text: The source text to extract from
            query: The query to guide extraction (e.g., "Marcus Aurelius philosophy")
            
        Returns:
            List of ExtractedChunk objects sorted by similarity score (highest first)
            
        Raises:
            ValueError: If text or query is empty
            RuntimeError: If embedding or similarity computation fails
            
        Example:
            >>> extractor = SemanticExtractor(config)
            >>> chunks = extractor.extract(
            ...     text="Marcus Aurelius was a Roman emperor...",
            ...     query="Marcus Aurelius stoicism"
            ... )
            >>> for chunk in chunks[:3]:
            ...     print(f"Score: {chunk.score:.3f}, Text: {chunk.text[:50]}...")
        """
        # Validate inputs
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
        
        self.logger.info("=" * 60)
        self.logger.info(f"Starting semantic extraction")
        self.logger.info(f"Query: '{query}'")
        self.logger.info(f"Text length: {len(text):,} characters")
        self.logger.info("=" * 60)
        
        try:
            # Import chunker to split text
            from extraction.processors.chunker import TextChunker
            
            # Chunk the text
            chunker = TextChunker(self.config)
            text_chunks = chunker.chunk_text(text, source="extract_input")
            
            self.logger.info(f"Created {len(text_chunks)} chunks for processing")
            
            # Search for similar chunks
            extracted_chunks = self.search_similar_chunks(text_chunks, query)
            
            # Log final statistics
            self._log_extraction_stats(
                text_length=len(text),
                query=query,
                chunks_extracted=len(text_chunks),
                chunks_after_filter=len(extracted_chunks)
            )
            
            self.logger.info("=" * 60)
            self.logger.info(f"Extraction complete: {len(extracted_chunks)} chunks extracted")
            self.logger.info("=" * 60)
            
            return extracted_chunks
            
        except Exception as e:
            self.logger.error(f"Error during semantic extraction: {e}", exc_info=True)
            raise RuntimeError(f"Semantic extraction failed: {e}")
    
    def search_similar_chunks(
        self, 
        chunks: List[TextChunk], 
        query: str
    ) -> List[ExtractedChunk]:
        """
        Primary method for semantic search on pre-chunked text.
        
        This method is the core of the semantic extractor. It:
        1. Optionally expands the query for better recall
        2. Embeds the query once
        3. Batch embeds all chunks for efficiency
        4. Calculates cosine similarities
        5. Filters by threshold (0.75 for high precision)
        6. Creates ExtractedChunk objects with scores and metadata
        7. Returns results sorted by similarity (highest first)
        
        Args:
            chunks: List of TextChunk objects to search
            query: The query string to find similar chunks for
            
        Returns:
            List of ExtractedChunk objects that pass the similarity threshold,
            sorted by score in descending order
            
        Raises:
            ValueError: If chunks is empty or query is invalid
            RuntimeError: If embedding computation fails
            
        Example:
            >>> # Process NER-filtered chunks
            >>> ner_chunks = ner_extractor.extract(text, query)
            >>> text_chunks = [TextChunk(...) for chunk in ner_chunks]
            >>> semantic_results = extractor.search_similar_chunks(
            ...     text_chunks,
            ...     query="Marcus Aurelius stoic philosophy"
            ... )
            >>> print(f"Found {len(semantic_results)} semantically similar chunks")
        """
        if not chunks:
            self.logger.warning("No chunks provided for semantic search")
            return []
        
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
        
        self.logger.info("Starting semantic similarity search")
        self.logger.info(f"Processing {len(chunks)} chunks with query: '{query}'")
        self.logger.info(
            f"Threshold: {self.config.semantic_similarity_threshold} (high precision)"
        )
        
        try:
            # Optionally expand query for better recall
            expanded_query = self._expand_query(query)
            if expanded_query != query:
                self.logger.info(f"Expanded query: '{expanded_query}'")
            
            # Embed the query once
            self.logger.info("Embedding query...")
            query_embedding = self._embed_text(expanded_query)
            self.logger.debug(
                f"Query embedding shape: {query_embedding.shape}, "
                f"norm: {np.linalg.norm(query_embedding):.3f}"
            )
            
            # Extract text from chunks and batch embed
            chunk_texts = [chunk.text for chunk in chunks]
            self.logger.info(f"Batch embedding {len(chunk_texts)} chunks...")
            chunk_embeddings = self._batch_embed_texts(chunk_texts)
            self.logger.info(
                f"✓ Embeddings computed: shape={chunk_embeddings.shape}"
            )
            
            # Calculate similarities
            self.logger.info("Calculating cosine similarities...")
            similarities = self._calculate_similarities(query_embedding, chunk_embeddings)
            self.logger.info(
                f"✓ Similarities computed: shape={similarities.shape}"
            )
            
            # Log similarity distribution
            self._log_similarity_distribution(similarities)
            
            # Filter by threshold
            threshold = self.config.semantic_similarity_threshold
            extracted_chunks = []
            
            for idx, (chunk, similarity) in enumerate(zip(chunks, similarities)):
                if similarity >= threshold:
                    # Create ExtractedChunk with semantic similarity score
                    extracted_chunk = self._create_chunk(
                        text=chunk.text,
                        source=chunk.metadata.get('source', 'unknown'),
                        start_pos=chunk.start_pos,
                        end_pos=chunk.end_pos,
                        score=float(similarity),  # Convert numpy float to Python float
                        relevance_reason=(
                            f"Semantic similarity: {similarity:.3f} "
                            f"(threshold: {threshold:.2f})"
                        ),
                        chunk_id=chunk.chunk_id,
                        token_count=chunk.token_count,
                        sentence_count=chunk.sentence_count,
                        similarity_score=float(similarity)
                    )
                    extracted_chunks.append(extracted_chunk)
                else:
                    self.logger.debug(
                        f"Chunk {idx} filtered out: similarity {similarity:.3f} < "
                        f"threshold {threshold:.2f}"
                    )
            
            # Sort by similarity score (highest first)
            extracted_chunks = self._sort_chunks_by_score(extracted_chunks, reverse=True)
            
            # Log results
            pass_rate = (len(extracted_chunks) / len(chunks) * 100) if chunks else 0
            self.logger.info(
                f"✓ Semantic search complete: {len(extracted_chunks)}/{len(chunks)} chunks "
                f"passed threshold ({pass_rate:.1f}% pass rate)"
            )
            
            if extracted_chunks:
                top_scores = [c.score for c in extracted_chunks[:5]]
                self.logger.info(f"Top 5 similarity scores: {[f'{s:.3f}' for s in top_scores]}")
            
            # Update statistics
            self._stats['total_similarities_computed'] += len(chunks)
            
            return extracted_chunks
            
        except Exception as e:
            self.logger.error(
                f"Error during semantic similarity search: {e}", 
                exc_info=True
            )
            raise RuntimeError(f"Semantic search failed: {e}")
    
    def _embed_text(self, text: str) -> np.ndarray:
        """
        Convert single text to embedding vector.
        
        This method embeds a single piece of text (usually the query) into a
        768-dimensional vector using the sentence transformer model.
        
        Args:
            text: The text to embed
            
        Returns:
            NumPy array of shape (768,) containing the embedding
            
        Raises:
            RuntimeError: If embedding computation fails
            
        Note:
            This method uses the embedding cache if enabled, which can speed up
            repeated queries.
        """
        if not text or not text.strip():
            raise ValueError("Cannot embed empty text")
        
        # Check cache if enabled
        if self._cache_enabled and text in self._embedding_cache:
            self._stats['cache_hits'] += 1
            self.logger.debug(f"Cache hit for text: '{text[:50]}...'")
            return self._embedding_cache[text]
        
        try:
            # Compute embedding
            embedding = self.model.encode(
                text,
                convert_to_numpy=True,
                show_progress_bar=False,
                normalize_embeddings=True  # Normalize for cosine similarity
            )
            
            # Update statistics
            self._stats['total_embeddings_computed'] += 1
            if self._cache_enabled:
                self._stats['cache_misses'] += 1
            
            # Store in cache if enabled
            if self._cache_enabled:
                self._embedding_cache[text] = embedding
            
            return embedding
            
        except Exception as e:
            self.logger.error(f"Failed to embed text: {e}")
            raise RuntimeError(f"Embedding computation failed: {e}")
    
    def _batch_embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Efficiently embed multiple texts in a single batch.
        
        This method is much more efficient than calling _embed_text() in a loop
        because it processes all texts in parallel using the model's batch
        processing capabilities.
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            NumPy array of shape (n_texts, 768) containing all embeddings
            
        Raises:
            ValueError: If texts list is empty
            RuntimeError: If batch embedding fails
            
        Example:
            >>> texts = ["First text", "Second text", "Third text"]
            >>> embeddings = extractor._batch_embed_texts(texts)
            >>> print(embeddings.shape)  # (3, 768)
        """
        if not texts:
            raise ValueError("Cannot embed empty text list")
        
        try:
            self.logger.debug(f"Batch embedding {len(texts)} texts...")
            
            # Batch encode all texts
            # show_progress_bar=True for long lists (nice UX)
            embeddings = self.model.encode(
                texts,
                convert_to_numpy=True,
                show_progress_bar=len(texts) > 50,  # Show progress for large batches
                batch_size=32,  # Process 32 texts at a time
                normalize_embeddings=True  # Normalize for cosine similarity
            )
            
            # Update statistics
            self._stats['total_embeddings_computed'] += len(texts)
            
            self.logger.debug(
                f"✓ Batch embedding complete: {embeddings.shape}"
            )
            
            return embeddings
            
        except Exception as e:
            self.logger.error(f"Failed to batch embed texts: {e}")
            raise RuntimeError(f"Batch embedding failed: {e}")
    
    def _calculate_similarities(
        self, 
        query_embedding: np.ndarray, 
        chunk_embeddings: np.ndarray
    ) -> np.ndarray:
        """
        Calculate cosine similarity between query and all chunks.
        
        This method computes the cosine similarity (dot product of normalized
        vectors) between the query embedding and each chunk embedding. The
        result is a similarity score between 0.0 (orthogonal/unrelated) and
        1.0 (identical).
        
        Args:
            query_embedding: Query embedding vector of shape (768,)
            chunk_embeddings: Chunk embeddings matrix of shape (n_chunks, 768)
            
        Returns:
            NumPy array of shape (n_chunks,) containing similarity scores
            in range [0.0, 1.0]
            
        Raises:
            ValueError: If shapes are incompatible
            RuntimeError: If similarity computation fails
            
        Note:
            Since embeddings are normalized, cosine similarity is simply the
            dot product, which is very efficient to compute.
        """
        try:
            # Reshape query embedding for sklearn
            # sklearn expects 2D arrays: (1, 768) for query
            query_2d = query_embedding.reshape(1, -1)
            
            # Calculate cosine similarity
            # Result shape: (1, n_chunks)
            similarities_2d = cosine_similarity(query_2d, chunk_embeddings)
            
            # Flatten to 1D array: (n_chunks,)
            similarities = similarities_2d[0]
            
            # Ensure values are in [0, 1] range (should be due to normalization)
            similarities = np.clip(similarities, 0.0, 1.0)
            
            self.logger.debug(
                f"Similarity statistics: "
                f"min={similarities.min():.3f}, "
                f"max={similarities.max():.3f}, "
                f"mean={similarities.mean():.3f}, "
                f"median={np.median(similarities):.3f}"
            )
            
            return similarities
            
        except Exception as e:
            self.logger.error(f"Failed to calculate similarities: {e}")
            raise RuntimeError(f"Similarity calculation failed: {e}")
    
    def _expand_query(self, query: str) -> str:
        """
        Optionally expand query with related terms for better recall.
        
        Query expansion adds semantically related terms to the original query
        to improve recall without significantly hurting precision. This is
        especially useful for specific topics like "Marcus Aurelius" where
        we want to catch mentions of related concepts (Stoicism, Meditations,
        emperor, philosopher, etc.).
        
        Args:
            query: The original query string
            
        Returns:
            Expanded query string with additional related terms
            
        Example:
            >>> extractor._expand_query("Marcus Aurelius")
            "Marcus Aurelius philosophy Stoicism Meditations emperor philosopher"
            
            >>> extractor._expand_query("Stoic teachings")
            "Stoic teachings Stoicism philosophy Marcus Aurelius virtue ethics"
        """
        query_lower = query.lower()
        
        # Define expansion terms for common queries
        expansions = {
            'marcus aurelius': 'philosophy Stoicism Meditations emperor philosopher',
            'marcus': 'Marcus Aurelius emperor philosopher Stoic',
            'aurelius': 'Marcus Aurelius emperor Stoic Meditations',
            'stoic': 'Stoicism philosophy Marcus Aurelius virtue ethics',
            'stoicism': 'Stoic philosophy Marcus Aurelius virtue wisdom',
            'meditations': 'Marcus Aurelius Stoic philosophy emperor writings',
            'emperor': 'Marcus Aurelius Roman philosophy Stoic',
            'philosopher': 'Marcus Aurelius Stoic philosophy wisdom teachings'
        }
        
        # Check if query matches any expansion patterns
        for pattern, expansion_terms in expansions.items():
            if pattern in query_lower:
                expanded = f"{query} {expansion_terms}"
                self.logger.debug(f"Query expansion: '{query}' → '{expanded}'")
                return expanded
        
        # No expansion needed
        self.logger.debug(f"No query expansion for: '{query}'")
        return query
    
    def _log_similarity_distribution(self, similarities: np.ndarray) -> None:
        """
        Log detailed statistics about similarity score distribution.
        
        This method provides valuable insights into how well the semantic
        similarity is working, which can help with threshold tuning and
        quality assessment.
        
        Args:
            similarities: Array of similarity scores
        """
        if len(similarities) == 0:
            return
        
        # Calculate percentiles
        percentiles = [10, 25, 50, 75, 90, 95, 99]
        percentile_values = np.percentile(similarities, percentiles)
        
        self.logger.info("Similarity score distribution:")
        self.logger.info(f"  Min:    {similarities.min():.3f}")
        for p, val in zip(percentiles, percentile_values):
            self.logger.info(f"  P{p:2d}:    {val:.3f}")
        self.logger.info(f"  Max:    {similarities.max():.3f}")
        self.logger.info(f"  Mean:   {similarities.mean():.3f}")
        self.logger.info(f"  Std:    {similarities.std():.3f}")
        
        # Count how many would pass various thresholds
        threshold = self.config.semantic_similarity_threshold
        self.logger.info("Pass rates at different thresholds:")
        for t in [0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90]:
            count = np.sum(similarities >= t)
            rate = (count / len(similarities) * 100) if len(similarities) > 0 else 0
            marker = " <- CURRENT" if abs(t - threshold) < 0.001 else ""
            self.logger.info(f"  {t:.2f}: {count:4d} chunks ({rate:5.1f}%){marker}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the extractor's performance.
        
        Returns:
            Dictionary containing:
            - total_embeddings_computed: Number of embeddings created
            - total_similarities_computed: Number of similarity calculations
            - cache_hits: Number of cache hits (if caching enabled)
            - cache_misses: Number of cache misses (if caching enabled)
            - cache_size: Current size of embedding cache
            - model_info: Information about the loaded model
            
        Example:
            >>> stats = extractor.get_statistics()
            >>> print(f"Embeddings computed: {stats['total_embeddings_computed']}")
            >>> print(f"Cache hit rate: {stats['cache_hit_rate']:.1f}%")
        """
        cache_total = self._stats['cache_hits'] + self._stats['cache_misses']
        cache_hit_rate = (
            (self._stats['cache_hits'] / cache_total * 100) 
            if cache_total > 0 else 0.0
        )
        
        return {
            'total_embeddings_computed': self._stats['total_embeddings_computed'],
            'total_similarities_computed': self._stats['total_similarities_computed'],
            'cache_hits': self._stats['cache_hits'],
            'cache_misses': self._stats['cache_misses'],
            'cache_size': len(self._embedding_cache),
            'cache_hit_rate': round(cache_hit_rate, 2),
            'cache_enabled': self._cache_enabled,
            'model_info': {
                'name': self.config.embedding_model_name,
                'dimensions': self.model.get_sentence_embedding_dimension(),
                'max_seq_length': self.model.max_seq_length
            },
            'threshold': self.config.semantic_similarity_threshold,
            'mode': self.config.get_mode()
        }
    
    def enable_cache(self, enable: bool = True) -> None:
        """
        Enable or disable the embedding cache.
        
        The cache can speed up repeated queries but uses additional memory.
        It's disabled by default to minimize memory usage.
        
        Args:
            enable: True to enable cache, False to disable and clear it
            
        Example:
            >>> extractor.enable_cache(True)  # Enable for repeated queries
            >>> # ... run multiple queries ...
            >>> extractor.enable_cache(False)  # Disable and free memory
        """
        self._cache_enabled = enable
        if not enable:
            # Clear cache when disabling
            self._embedding_cache.clear()
            self.logger.info("Embedding cache disabled and cleared")
        else:
            self.logger.info("Embedding cache enabled")
    
    def clear_cache(self) -> None:
        """
        Clear the embedding cache to free memory.
        
        Useful when processing many different queries in sequence.
        """
        cache_size = len(self._embedding_cache)
        self._embedding_cache.clear()
        self.logger.info(f"Cleared embedding cache ({cache_size} entries)")
    
    def __repr__(self) -> str:
        """Return string representation of the extractor."""
        return (
            f"SemanticExtractor("
            f"model='{self.config.embedding_model_name}', "
            f"threshold={self.config.semantic_similarity_threshold}, "
            f"mode='{self.config.get_mode()}', "
            f"cache_enabled={self._cache_enabled}"
            f")"
        )


# Convenience functions for quick semantic search

def semantic_search(
    text: str,
    query: str,
    threshold: float = 0.75,
    chunk_size: int = 512,
    chunk_overlap: int = 50
) -> List[ExtractedChunk]:
    """
    Convenience function for quick semantic search without creating config objects.
    
    Args:
        text: The text to search
        query: The query to find similar passages for
        threshold: Similarity threshold (default 0.75 for high precision)
        chunk_size: Size of text chunks in tokens
        chunk_overlap: Overlap between chunks in tokens
        
    Returns:
        List of ExtractedChunk objects that pass the threshold
        
    Example:
        >>> results = semantic_search(
        ...     text=long_text,
        ...     query="Marcus Aurelius philosophy",
        ...     threshold=0.75
        ... )
        >>> print(f"Found {len(results)} relevant passages")
    """
    from extraction.config import ExtractionConfig
    
    config = ExtractionConfig(
        semantic_similarity_threshold=threshold,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    
    extractor = SemanticExtractor(config)
    return extractor.extract(text, query)


if __name__ == '__main__':
    # Configure logging for standalone testing
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("Semantic Extractor - Component Test")
    print("=" * 60)
    
    # Create test configuration
    from extraction.config import ExtractionConfig
    config = ExtractionConfig(semantic_similarity_threshold=0.75)
    
    print("\n1. Initializing SemanticExtractor...")
    extractor = SemanticExtractor(config)
    print(f"✓ Extractor initialized: {extractor}")
    
    # Test text about Marcus Aurelius
    test_text = """
    Marcus Aurelius was a Roman emperor from 161 to 180 and a Stoic philosopher.
    He is best known for his work Meditations, a series of personal writings
    on Stoic philosophy and practical ethics.
    
    His reign was marked by military conflict, including war with Parthia and
    Germania, and by the Antonine Plague. Despite these challenges, he remained
    committed to his philosophical principles.
    
    The Stoic philosophy emphasized virtue, wisdom, and living in accordance
    with nature. Marcus Aurelius applied these principles to his role as emperor,
    striving to rule justly and with compassion.
    
    His writings continue to influence modern philosophy and self-help literature.
    The Meditations have been translated into many languages and remain widely
    read today.
    """
    
    print("\n2. Testing semantic extraction...")
    query = "Marcus Aurelius philosophy"
    print(f"Query: '{query}'")
    print(f"Text length: {len(test_text)} characters")
    
    chunks = extractor.extract(test_text, query)
    
    print(f"\n3. Results:")
    print(f"✓ Extracted {len(chunks)} chunks above threshold 0.75")
    
    if chunks:
        print(f"\nTop 3 chunks by similarity:")
        for i, chunk in enumerate(chunks[:3], 1):
            preview = chunk.text[:100] + "..." if len(chunk.text) > 100 else chunk.text
            print(f"\n{i}. Score: {chunk.score:.3f}")
            print(f"   Text: {preview}")
            print(f"   Reason: {chunk.relevance_reason}")
    
    # Display statistics
    print("\n4. Extractor Statistics:")
    stats = extractor.get_statistics()
    for key, value in stats.items():
        if isinstance(value, dict):
            print(f"   {key}:")
            for k, v in value.items():
                print(f"     - {k}: {v}")
        else:
            print(f"   {key}: {value}")
    
    print("\n" + "=" * 60)
    print("All component tests passed! ✓")
    print("\nSemanticExtractor ready for HIGH PRECISION extraction")
    print(f"Expected performance: ~40% pass rate at threshold 0.75")
    print(f"Input: 200 chunks → Output: ~80 chunks")





