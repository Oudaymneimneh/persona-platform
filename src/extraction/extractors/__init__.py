"""
Extraction Extractors Module

This module provides various extraction strategies for identifying and extracting
relevant passages about Marcus Aurelius from diverse text sources.

Available Extractors:
- BaseExtractor: Abstract base class for all extractors
- SemanticExtractor: Semantic similarity-based extraction using sentence transformers
- NERExtractor: Named Entity Recognition-based extraction (if available)
- LLMExtractor: LLM-based extraction with relevance scoring (if available)

Author: Marcus AI Team
"""

from extraction.extractors.base_extractor import (
    BaseExtractor,
    ExtractedChunk,
    validate_extracted_chunks,
    merge_overlapping_chunks
)

from extraction.extractors.semantic_extractor import (
    SemanticExtractor,
    semantic_search
)

# Import NER extractor if available
try:
    from extraction.extractors.ner_extractor import NERExtractor
except ImportError:
    NERExtractor = None

# Import LLM extractor if available
try:
    from extraction.extractors.llm_extractor import LLMExtractor, validate_with_llm
except ImportError:
    LLMExtractor = None
    validate_with_llm = None


__all__ = [
    # Base classes and utilities
    'BaseExtractor',
    'ExtractedChunk',
    'validate_extracted_chunks',
    'merge_overlapping_chunks',
    
    # Extractors
    'SemanticExtractor',
    'NERExtractor',
    'LLMExtractor',
    
    # Convenience functions
    'semantic_search',
    'validate_with_llm',
]

