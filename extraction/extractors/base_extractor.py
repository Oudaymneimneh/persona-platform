"""
Base Extractor Module

This module provides the abstract base class that all extractors inherit from,
along with the ExtractedChunk dataclass for representing extracted text segments.

The BaseExtractor class defines the common interface and shared functionality for
all extraction strategies (semantic, NER, LLM-based, etc.), ensuring consistency
and reusability across the extraction pipeline.

Author: Marcus AI Team
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging
from dataclasses import dataclass, field

from extraction.config import ExtractionConfig

# Configure module logger
logger = logging.getLogger(__name__)


@dataclass
class ExtractedChunk:
    """
    Represents a single extracted chunk of text.
    
    This dataclass encapsulates all information about an extracted text segment,
    including its content, source, position, metadata, and relevance scoring.
    
    Attributes:
        text: The actual text content of the chunk
        source: The source identifier (e.g., file path, URL, document ID)
        start_pos: Starting character position in the source text
        end_pos: Ending character position in the source text
        metadata: Additional metadata about the chunk (e.g., extractor type, entities)
        score: Relevance/confidence score (0.0 to 1.0 or higher depending on scorer)
        relevance_reason: Human-readable explanation of why this chunk is relevant
    
    Example:
        >>> chunk = ExtractedChunk(
        ...     text="Marcus Aurelius was a Roman emperor...",
        ...     source="meditations.txt",
        ...     start_pos=0,
        ...     end_pos=42,
        ...     metadata={"entities": ["Marcus Aurelius"]},
        ...     score=0.95,
        ...     relevance_reason="Direct mention of Marcus Aurelius"
        ... )
    """
    text: str
    source: str
    start_pos: int
    end_pos: int
    metadata: Dict[str, Any] = field(default_factory=dict)
    score: float = 0.0
    relevance_reason: str = ""
    
    def __post_init__(self):
        """Validate chunk data after initialization."""
        if not self.text:
            logger.warning(f"Empty text in chunk from {self.source}")
        
        if self.start_pos < 0:
            raise ValueError(f"start_pos must be non-negative, got {self.start_pos}")
        
        if self.end_pos < self.start_pos:
            raise ValueError(
                f"end_pos ({self.end_pos}) must be >= start_pos ({self.start_pos})"
            )
        
        if not isinstance(self.metadata, dict):
            raise TypeError(f"metadata must be a dict, got {type(self.metadata)}")
    
    def length(self) -> int:
        """
        Get the length of the chunk text.
        
        Returns:
            Number of characters in the chunk text
        """
        return len(self.text)
    
    def position_range(self) -> tuple[int, int]:
        """
        Get the position range of the chunk.
        
        Returns:
            Tuple of (start_pos, end_pos)
        """
        return (self.start_pos, self.end_pos)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert chunk to dictionary representation.
        
        Returns:
            Dictionary containing all chunk attributes
        """
        return {
            'text': self.text,
            'source': self.source,
            'start_pos': self.start_pos,
            'end_pos': self.end_pos,
            'metadata': self.metadata,
            'score': self.score,
            'relevance_reason': self.relevance_reason
        }
    
    def __repr__(self) -> str:
        """Return detailed string representation."""
        text_preview = self.text[:50] + "..." if len(self.text) > 50 else self.text
        return (
            f"ExtractedChunk("
            f"source='{self.source}', "
            f"text='{text_preview}', "
            f"pos={self.start_pos}-{self.end_pos}, "
            f"score={self.score:.3f})"
        )


class BaseExtractor(ABC):
    """
    Abstract base class for all extractors.
    
    This class defines the common interface that all extractor implementations
    must follow. It provides shared functionality for validation, filtering,
    and logging, while requiring subclasses to implement the core extraction logic.
    
    All extractors (Semantic, NER, LLM, etc.) should inherit from this class
    and implement the abstract `extract` method.
    
    Attributes:
        config: ExtractionConfig instance containing all configuration parameters
        logger: Logger instance for this extractor
        _extractor_name: Name of the extractor (set by subclasses)
    
    Example:
        >>> class MyExtractor(BaseExtractor):
        ...     def extract(self, text: str, query: str) -> List[ExtractedChunk]:
        ...         # Implementation here
        ...         pass
        ...
        >>> config = ExtractionConfig()
        >>> extractor = MyExtractor(config)
        >>> chunks = extractor.extract("Some text...", "Marcus Aurelius")
    """
    
    def __init__(self, config: ExtractionConfig):
        """
        Initialize the base extractor.
        
        Args:
            config: ExtractionConfig instance with extraction parameters
            
        Raises:
            TypeError: If config is not an ExtractionConfig instance
        """
        if not isinstance(config, ExtractionConfig):
            raise TypeError(
                f"config must be an ExtractionConfig instance, got {type(config)}"
            )
        
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        self._extractor_name = self.__class__.__name__
        
        self.logger.info(
            f"Initialized {self._extractor_name} with config mode: "
            f"{self.config.get_mode()}"
        )
    
    @abstractmethod
    def extract(self, text: str, query: str) -> List[ExtractedChunk]:
        """
        Extract relevant chunks from text based on query.
        
        This is the main method that subclasses must implement. It should
        analyze the input text and return a list of relevant chunks based
        on the extraction strategy (semantic, NER, LLM, etc.).
        
        Args:
            text: The source text to extract from
            query: The query or topic to guide extraction (e.g., "Marcus Aurelius")
            
        Returns:
            List of ExtractedChunk objects, sorted by relevance (highest first)
            
        Raises:
            NotImplementedError: If subclass doesn't implement this method
            ValueError: If text or query is empty
        
        Note:
            Implementations should:
            1. Validate input parameters
            2. Apply the extraction strategy
            3. Score/rank the results
            4. Return sorted chunks (highest score first)
        """
        pass
    
    def validate_chunk(self, chunk: ExtractedChunk) -> bool:
        """
        Validate that a chunk meets quality requirements.
        
        This method checks that a chunk satisfies the minimum quality criteria
        defined in the configuration, including length requirements and entity
        matching rules.
        
        Args:
            chunk: The ExtractedChunk to validate
            
        Returns:
            True if chunk is valid, False otherwise
            
        Example:
            >>> chunk = ExtractedChunk(text="Short", source="test", ...)
            >>> extractor.validate_chunk(chunk)
            False  # If min_chunk_length > 5
        """
        try:
            # Check minimum length requirement
            if chunk.length() < self.config.min_chunk_length:
                self.logger.debug(
                    f"Chunk failed validation: length {chunk.length()} < "
                    f"minimum {self.config.min_chunk_length}"
                )
                return False
            
            # Check entity matching requirement if enabled
            if self.config.require_entity_match:
                has_entity = self._check_entity_match(chunk)
                if not has_entity:
                    self.logger.debug(
                        f"Chunk failed validation: no required entity match"
                    )
                    return False
            
            # Check that chunk has valid text
            if not chunk.text or not chunk.text.strip():
                self.logger.debug("Chunk failed validation: empty or whitespace text")
                return False
            
            # Check that positions are valid
            if chunk.end_pos <= chunk.start_pos:
                self.logger.debug(
                    f"Chunk failed validation: invalid position range "
                    f"{chunk.start_pos}-{chunk.end_pos}"
                )
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating chunk: {e}")
            return False
    
    def filter_by_threshold(
        self, 
        chunks: List[ExtractedChunk],
        threshold: Optional[float] = None
    ) -> List[ExtractedChunk]:
        """
        Filter chunks by score threshold.
        
        Removes chunks that don't meet the minimum confidence/relevance score.
        Uses the configuration's min_confidence_score by default.
        
        Args:
            chunks: List of ExtractedChunk objects to filter
            threshold: Optional custom threshold (uses config default if None)
            
        Returns:
            Filtered list of chunks that meet the threshold
            
        Example:
            >>> chunks = [
            ...     ExtractedChunk(..., score=0.9),
            ...     ExtractedChunk(..., score=0.5),
            ... ]
            >>> filtered = extractor.filter_by_threshold(chunks, threshold=0.7)
            >>> len(filtered)
            1  # Only the 0.9 score chunk
        """
        if threshold is None:
            threshold = self.config.min_confidence_score
        
        original_count = len(chunks)
        filtered_chunks = [chunk for chunk in chunks if chunk.score >= threshold]
        filtered_count = len(filtered_chunks)
        
        if filtered_count < original_count:
            self.logger.debug(
                f"Filtered {original_count - filtered_count} chunks below "
                f"threshold {threshold:.2f} ({filtered_count} remaining)"
            )
        
        return filtered_chunks
    
    def get_extractor_name(self) -> str:
        """
        Get the name of this extractor.
        
        Returns:
            String name of the extractor class
            
        Example:
            >>> extractor.get_extractor_name()
            'SemanticExtractor'
        """
        return self._extractor_name
    
    def _check_entity_match(self, chunk: ExtractedChunk) -> bool:
        """
        Check if chunk contains required entity mentions.
        
        This helper method checks for mentions of Marcus Aurelius or related
        terms (emperor, philosopher, stoic, etc.) if entity matching is required.
        
        Args:
            chunk: The ExtractedChunk to check
            
        Returns:
            True if chunk contains required entities, False otherwise
            
        Note:
            This is a simple keyword-based check. Subclasses may override
            with more sophisticated entity detection.
        """
        # Define required entities/keywords
        required_keywords = [
            'marcus',
            'aurelius',
            'emperor',
            'philosopher',
            'stoic',
            'meditations',
            'antoninus'
        ]
        
        # Convert text to lowercase for case-insensitive matching
        text_lower = chunk.text.lower()
        
        # Check if any required keyword is present
        for keyword in required_keywords:
            if keyword in text_lower:
                return True
        
        return False
    
    def _sort_chunks_by_score(
        self, 
        chunks: List[ExtractedChunk],
        reverse: bool = True
    ) -> List[ExtractedChunk]:
        """
        Sort chunks by their relevance score.
        
        Args:
            chunks: List of ExtractedChunk objects to sort
            reverse: If True, sort descending (highest first), else ascending
            
        Returns:
            Sorted list of chunks
            
        Example:
            >>> chunks = [
            ...     ExtractedChunk(..., score=0.5),
            ...     ExtractedChunk(..., score=0.9),
            ... ]
            >>> sorted_chunks = extractor._sort_chunks_by_score(chunks)
            >>> sorted_chunks[0].score
            0.9
        """
        try:
            return sorted(chunks, key=lambda c: c.score, reverse=reverse)
        except Exception as e:
            self.logger.error(f"Error sorting chunks: {e}")
            return chunks
    
    def _log_extraction_stats(
        self, 
        text_length: int,
        query: str,
        chunks_extracted: int,
        chunks_after_filter: Optional[int] = None
    ) -> None:
        """
        Log statistics about an extraction operation.
        
        Args:
            text_length: Length of input text in characters
            query: The extraction query
            chunks_extracted: Number of chunks initially extracted
            chunks_after_filter: Optional count after filtering
        """
        self.logger.info(
            f"{self._extractor_name} extraction complete: "
            f"query='{query}', text_length={text_length}, "
            f"chunks={chunks_extracted}"
        )
        
        if chunks_after_filter is not None:
            filtered = chunks_extracted - chunks_after_filter
            self.logger.info(
                f"After filtering: {chunks_after_filter} chunks "
                f"({filtered} filtered out)"
            )
    
    def _create_chunk(
        self,
        text: str,
        source: str,
        start_pos: int,
        end_pos: int,
        score: float = 0.0,
        relevance_reason: str = "",
        **metadata_kwargs
    ) -> ExtractedChunk:
        """
        Helper method to create an ExtractedChunk with consistent metadata.
        
        Args:
            text: The chunk text
            source: Source identifier
            start_pos: Starting position
            end_pos: Ending position
            score: Relevance score
            relevance_reason: Explanation of relevance
            **metadata_kwargs: Additional metadata fields
            
        Returns:
            ExtractedChunk instance
            
        Example:
            >>> chunk = extractor._create_chunk(
            ...     text="Marcus Aurelius...",
            ...     source="book.txt",
            ...     start_pos=0,
            ...     end_pos=100,
            ...     score=0.95,
            ...     extractor_type="semantic"
            ... )
        """
        metadata = {
            'extractor': self._extractor_name,
            **metadata_kwargs
        }
        
        return ExtractedChunk(
            text=text,
            source=source,
            start_pos=start_pos,
            end_pos=end_pos,
            metadata=metadata,
            score=score,
            relevance_reason=relevance_reason
        )
    
    def __repr__(self) -> str:
        """Return string representation of the extractor."""
        return f"{self._extractor_name}(config_mode={self.config.get_mode()})"


# Validation helper functions

def validate_extracted_chunks(chunks: List[ExtractedChunk]) -> tuple[bool, List[str]]:
    """
    Validate a list of extracted chunks and return any errors.
    
    Args:
        chunks: List of ExtractedChunk objects to validate
        
    Returns:
        Tuple of (is_valid, error_messages)
        
    Example:
        >>> chunks = [ExtractedChunk(...), ExtractedChunk(...)]
        >>> is_valid, errors = validate_extracted_chunks(chunks)
        >>> if not is_valid:
        ...     print(f"Validation errors: {errors}")
    """
    errors = []
    
    if not isinstance(chunks, list):
        return False, ["chunks must be a list"]
    
    for i, chunk in enumerate(chunks):
        if not isinstance(chunk, ExtractedChunk):
            errors.append(f"Item {i} is not an ExtractedChunk instance")
            continue
        
        if not chunk.text:
            errors.append(f"Chunk {i} has empty text")
        
        if chunk.start_pos < 0:
            errors.append(f"Chunk {i} has negative start_pos: {chunk.start_pos}")
        
        if chunk.end_pos < chunk.start_pos:
            errors.append(
                f"Chunk {i} has end_pos < start_pos: "
                f"{chunk.end_pos} < {chunk.start_pos}"
            )
    
    is_valid = len(errors) == 0
    return is_valid, errors


def merge_overlapping_chunks(
    chunks: List[ExtractedChunk],
    overlap_threshold: float = 0.5
) -> List[ExtractedChunk]:
    """
    Merge chunks that have significant text overlap.
    
    This function identifies chunks that overlap by more than the threshold
    percentage and merges them into single chunks, taking the highest score.
    
    Args:
        chunks: List of ExtractedChunk objects
        overlap_threshold: Minimum overlap ratio to trigger merge (0.0 to 1.0)
        
    Returns:
        List of merged chunks
        
    Note:
        Chunks must have the same source to be merged.
    """
    if not chunks:
        return []
    
    # Sort chunks by start position
    sorted_chunks = sorted(chunks, key=lambda c: c.start_pos)
    merged = []
    
    current = sorted_chunks[0]
    
    for next_chunk in sorted_chunks[1:]:
        # Only merge chunks from the same source
        if current.source != next_chunk.source:
            merged.append(current)
            current = next_chunk
            continue
        
        # Calculate overlap
        overlap_start = max(current.start_pos, next_chunk.start_pos)
        overlap_end = min(current.end_pos, next_chunk.end_pos)
        overlap_length = max(0, overlap_end - overlap_start)
        
        min_length = min(
            current.end_pos - current.start_pos,
            next_chunk.end_pos - next_chunk.start_pos
        )
        
        overlap_ratio = overlap_length / min_length if min_length > 0 else 0
        
        # Merge if overlap exceeds threshold
        if overlap_ratio >= overlap_threshold:
            # Create merged chunk
            merged_start = min(current.start_pos, next_chunk.start_pos)
            merged_end = max(current.end_pos, next_chunk.end_pos)
            merged_score = max(current.score, next_chunk.score)
            
            # Merge metadata
            merged_metadata = {**current.metadata, **next_chunk.metadata}
            
            # Use the text from the higher-scoring chunk
            merged_text = (
                current.text if current.score >= next_chunk.score 
                else next_chunk.text
            )
            
            current = ExtractedChunk(
                text=merged_text,
                source=current.source,
                start_pos=merged_start,
                end_pos=merged_end,
                metadata=merged_metadata,
                score=merged_score,
                relevance_reason=f"Merged: {current.relevance_reason}"
            )
        else:
            merged.append(current)
            current = next_chunk
    
    # Don't forget the last chunk
    merged.append(current)
    
    return merged


if __name__ == '__main__':
    # Configure logging for standalone testing
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("Base Extractor Module - Component Test\n")
    print("=" * 60)
    
    # Test ExtractedChunk creation
    print("\n1. Testing ExtractedChunk creation...")
    chunk = ExtractedChunk(
        text="Marcus Aurelius was a Roman emperor and Stoic philosopher.",
        source="test_document.txt",
        start_pos=0,
        end_pos=58,
        metadata={'entities': ['Marcus Aurelius'], 'category': 'biography'},
        score=0.92,
        relevance_reason="Direct mention and biographical content"
    )
    print(f"✓ Created chunk: {chunk}")
    print(f"  Length: {chunk.length()}")
    print(f"  Position range: {chunk.position_range()}")
    
    # Test validation
    print("\n2. Testing chunk validation...")
    try:
        invalid_chunk = ExtractedChunk(
            text="Test",
            source="test",
            start_pos=10,
            end_pos=5,  # Invalid: end < start
            metadata={}
        )
    except ValueError as e:
        print(f"✓ Correctly caught invalid chunk: {e}")
    
    # Test BaseExtractor (cannot instantiate abstract class)
    print("\n3. Testing BaseExtractor...")
    print("  Cannot instantiate abstract BaseExtractor directly")
    print("  Subclasses must implement extract() method")
    
    # Test validation helper
    print("\n4. Testing validation helper...")
    chunks = [chunk]
    is_valid, errors = validate_extracted_chunks(chunks)
    print(f"✓ Validation result: valid={is_valid}, errors={errors}")
    
    print("\n" + "=" * 60)
    print("All component tests passed! ✓")
    print("\nNext: Implement concrete extractor classes that inherit from BaseExtractor")





