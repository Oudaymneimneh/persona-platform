"""
Text chunking processor that splits text into overlapping chunks while preserving sentence boundaries.

This module provides intelligent text chunking optimized for large historical texts.
It ensures chunks respect sentence boundaries and implements smart overlap for better
context preservation in downstream processing.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import logging
import nltk
from nltk.tokenize import sent_tokenize

from extraction.config import ExtractionConfig


# Ensure NLTK punkt tokenizer is available
# Try punkt_tab first (newer NLTK versions), fallback to punkt (older versions)
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    try:
        logging.info("Downloading NLTK punkt_tab tokenizer...")
        nltk.download('punkt_tab', quiet=True)
    except Exception:
        # Fallback to older punkt if punkt_tab fails
        logging.info("Downloading NLTK punkt tokenizer (fallback)...")
        nltk.download('punkt', quiet=True)


@dataclass
class TextChunk:
    """
    Represents a chunk of text with metadata.
    
    Attributes:
        text: The actual text content of the chunk
        start_pos: Starting character position in original text
        end_pos: Ending character position in original text
        chunk_id: Sequential identifier for this chunk
        token_count: Estimated number of tokens in the chunk
        sentence_count: Number of complete sentences in the chunk
        metadata: Additional metadata about the chunk (source, overlaps, etc.)
    """
    text: str
    start_pos: int
    end_pos: int
    chunk_id: int
    token_count: int
    sentence_count: int
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __repr__(self) -> str:
        """Return concise representation of the chunk."""
        preview = self.text[:50] + "..." if len(self.text) > 50 else self.text
        return (f"TextChunk(id={self.chunk_id}, tokens={self.token_count}, "
                f"sentences={self.sentence_count}, text='{preview}')")


class TextChunker:
    """
    Smart text chunker that splits text into overlapping chunks while preserving sentence boundaries.
    
    This chunker is designed to:
    - Never break sentences in the middle
    - Apply configurable overlap between chunks for context preservation
    - Handle edge cases like very long sentences and short texts
    - Provide detailed metadata for each chunk
    - Process large texts efficiently
    
    Example:
        >>> config = ExtractionConfig(chunk_size=512, chunk_overlap=50)
        >>> chunker = TextChunker(config)
        >>> chunks = chunker.chunk_text(long_text, source="gibbon_vol1.txt")
        >>> print(f"Created {len(chunks)} chunks")
    """
    
    def __init__(self, config: ExtractionConfig):
        """
        Initialize the text chunker.
        
        Args:
            config: ExtractionConfig containing chunk_size and chunk_overlap settings
        """
        self.config = config
        self.chunk_size = config.chunk_size
        self.overlap = config.chunk_overlap
        self.logger = logging.getLogger(__name__)
        
        # Validate configuration
        if self.chunk_size <= 0:
            raise ValueError(f"chunk_size must be positive, got {self.chunk_size}")
        if self.overlap < 0:
            raise ValueError(f"chunk_overlap must be non-negative, got {self.overlap}")
        if self.overlap >= self.chunk_size:
            raise ValueError(f"chunk_overlap ({self.overlap}) must be less than chunk_size ({self.chunk_size})")
        
        self.logger.info(f"Initialized TextChunker with chunk_size={self.chunk_size}, overlap={self.overlap}")
    
    def chunk_text(self, text: str, source: str = "unknown") -> List[TextChunk]:
        """
        Split text into overlapping chunks while respecting sentence boundaries.
        
        This is the main entry point for chunking. It:
        1. Splits text into sentences using NLTK
        2. Groups sentences into chunks of approximately chunk_size tokens
        3. Adds overlap between chunks for context
        4. Creates TextChunk objects with full metadata
        
        Args:
            text: The text to chunk
            source: Source identifier for tracking (filename, chapter, etc.)
            
        Returns:
            List of TextChunk objects
            
        Raises:
            ValueError: If text is empty or invalid
        """
        if not text or not text.strip():
            self.logger.warning(f"Empty text provided from source: {source}")
            return []
        
        self.logger.info(f"Chunking text from source: {source} (length: {len(text)} chars)")
        
        try:
            # Tokenize into sentences
            sentences = sent_tokenize(text)
            self.logger.debug(f"Split into {len(sentences)} sentences")
            
            if not sentences:
                return []
            
            chunks = []
            current_pos = 0
            chunk_id = 0
            sentence_idx = 0
            
            while sentence_idx < len(sentences):
                # Collect sentences for this chunk
                chunk_sentences = []
                chunk_tokens = 0
                chunk_start_pos = current_pos
                
                # Add sentences until we reach chunk_size
                while sentence_idx < len(sentences):
                    sentence = sentences[sentence_idx]
                    sentence_tokens = self._estimate_tokens(sentence)
                    
                    # If adding this sentence would exceed chunk_size and we already have sentences
                    if chunk_tokens + sentence_tokens > self.chunk_size and chunk_sentences:
                        break
                    
                    # Add the sentence
                    chunk_sentences.append(sentence)
                    chunk_tokens += sentence_tokens
                    sentence_idx += 1
                    
                    # If this is a very long sentence that exceeds chunk_size by itself
                    # we still add it and move on (avoid infinite loop)
                    if chunk_tokens >= self.chunk_size:
                        break
                
                # Create the chunk
                if chunk_sentences:
                    chunk = self._create_chunk_with_sentences(
                        chunk_sentences,
                        chunk_start_pos,
                        chunk_id,
                        source
                    )
                    chunks.append(chunk)
                    chunk_id += 1
                    
                    # Update position
                    current_pos = chunk.end_pos
                    
                    # Handle overlap for next chunk
                    if sentence_idx < len(sentences) and self.overlap > 0:
                        # Determine how many sentences to overlap
                        overlap_sentences = self._get_overlap_sentences(chunk_sentences, self.overlap)
                        
                        if overlap_sentences:
                            # Back up the sentence index
                            sentence_idx -= len(overlap_sentences)
                            # Back up the position to start of overlap
                            overlap_text = " ".join(overlap_sentences)
                            current_pos -= len(overlap_text)
                            self.logger.debug(f"Added overlap of {len(overlap_sentences)} sentences "
                                            f"({len(overlap_text)} chars)")
            
            self.logger.info(f"Created {len(chunks)} chunks from {source}")
            
            # Validate the chunks
            if not self.validate_chunks(chunks):
                self.logger.warning(f"Chunk validation found issues for source: {source}")
            
            return chunks
            
        except Exception as e:
            self.logger.error(f"Error chunking text from {source}: {e}", exc_info=True)
            raise
    
    def _estimate_tokens(self, text: str) -> int:
        """
        Estimate the number of tokens in text.
        
        Uses a simple heuristic: 1 token ≈ 4 characters.
        This is a reasonable approximation for English text.
        
        Args:
            text: The text to estimate
            
        Returns:
            Estimated token count
        """
        # Simple heuristic: ~4 characters per token
        # This works reasonably well for English text
        return max(1, len(text) // 4)
    
    def _create_chunk_with_sentences(
        self,
        sentences: List[str],
        start_pos: int,
        chunk_id: int,
        source: str
    ) -> TextChunk:
        """
        Build a TextChunk from complete sentences.
        
        Args:
            sentences: List of complete sentences for this chunk
            start_pos: Starting character position in original text
            chunk_id: Sequential identifier for this chunk
            source: Source identifier
            
        Returns:
            TextChunk object with full metadata
        """
        # Join sentences with spaces
        chunk_text = " ".join(sentences)
        
        # Calculate positions
        end_pos = start_pos + len(chunk_text)
        
        # Calculate token count
        token_count = self._estimate_tokens(chunk_text)
        
        # Build metadata
        metadata = {
            "source": source,
            "sentence_count": len(sentences),
            "char_count": len(chunk_text),
            "first_sentence": sentences[0][:100] if sentences else "",
            "last_sentence": sentences[-1][:100] if sentences else ""
        }
        
        chunk = TextChunk(
            text=chunk_text,
            start_pos=start_pos,
            end_pos=end_pos,
            chunk_id=chunk_id,
            token_count=token_count,
            sentence_count=len(sentences),
            metadata=metadata
        )
        
        self.logger.debug(f"Created {chunk}")
        return chunk
    
    def _get_overlap_sentences(self, sentences: List[str], num_tokens: int) -> List[str]:
        """
        Get sentences from the end that fit within the overlap window.
        
        This method works backwards from the end of the sentence list,
        collecting sentences until we reach approximately num_tokens.
        
        Args:
            sentences: List of sentences to select from
            num_tokens: Target number of tokens for overlap
            
        Returns:
            List of sentences that fit in overlap window
        """
        if not sentences or num_tokens <= 0:
            return []
        
        overlap_sentences = []
        total_tokens = 0
        
        # Work backwards from the end
        for sentence in reversed(sentences):
            sentence_tokens = self._estimate_tokens(sentence)
            
            # If adding this sentence would exceed overlap, stop
            if total_tokens + sentence_tokens > num_tokens and overlap_sentences:
                break
            
            overlap_sentences.insert(0, sentence)
            total_tokens += sentence_tokens
        
        return overlap_sentences
    
    def validate_chunks(self, chunks: List[TextChunk]) -> bool:
        """
        Validate that chunks are properly formed.
        
        Checks:
        - Chunks have sequential IDs
        - Positions are monotonically increasing
        - No negative token or sentence counts
        - Chunks have actual content
        
        Args:
            chunks: List of chunks to validate
            
        Returns:
            True if all validations pass, False otherwise
        """
        if not chunks:
            return True
        
        valid = True
        
        for i, chunk in enumerate(chunks):
            # Check ID sequence
            if chunk.chunk_id != i:
                self.logger.warning(f"Chunk ID mismatch: expected {i}, got {chunk.chunk_id}")
                valid = False
            
            # Check positions
            if chunk.start_pos < 0 or chunk.end_pos < 0:
                self.logger.warning(f"Negative positions in chunk {i}: "
                                  f"start={chunk.start_pos}, end={chunk.end_pos}")
                valid = False
            
            if chunk.end_pos <= chunk.start_pos:
                self.logger.warning(f"Invalid position range in chunk {i}: "
                                  f"start={chunk.start_pos}, end={chunk.end_pos}")
                valid = False
            
            # Check counts
            if chunk.token_count <= 0:
                self.logger.warning(f"Zero or negative token count in chunk {i}: {chunk.token_count}")
                valid = False
            
            if chunk.sentence_count <= 0:
                self.logger.warning(f"Zero or negative sentence count in chunk {i}: {chunk.sentence_count}")
                valid = False
            
            # Check content
            if not chunk.text or not chunk.text.strip():
                self.logger.warning(f"Empty text in chunk {i}")
                valid = False
            
            # Check position continuity (allowing for overlaps)
            if i > 0:
                prev_chunk = chunks[i - 1]
                # Current chunk should start at or before previous chunk's end
                if chunk.start_pos > prev_chunk.end_pos:
                    self.logger.warning(f"Gap detected between chunks {i-1} and {i}: "
                                      f"prev_end={prev_chunk.end_pos}, curr_start={chunk.start_pos}")
                    valid = False
        
        if valid:
            self.logger.debug(f"Validation passed for {len(chunks)} chunks")
        else:
            self.logger.warning(f"Validation failed for some chunks")
        
        return valid
    
    def get_chunk_statistics(self, chunks: List[TextChunk]) -> Dict[str, Any]:
        """
        Calculate statistics about the chunks.
        
        Useful for monitoring, debugging, and optimization.
        
        Args:
            chunks: List of chunks to analyze
            
        Returns:
            Dictionary containing statistics
        """
        if not chunks:
            return {
                "total_chunks": 0,
                "avg_token_count": 0,
                "avg_sentence_count": 0,
                "avg_char_count": 0,
                "min_token_count": 0,
                "max_token_count": 0,
                "total_tokens": 0,
                "total_chars": 0,
                "overlap_percentage": 0.0
            }
        
        total_tokens = sum(chunk.token_count for chunk in chunks)
        total_sentences = sum(chunk.sentence_count for chunk in chunks)
        total_chars = sum(len(chunk.text) for chunk in chunks)
        
        token_counts = [chunk.token_count for chunk in chunks]
        
        # Estimate overlap: if chunks were non-overlapping, total would be less
        # This is an approximation based on total text vs sum of chunk sizes
        if len(chunks) > 1:
            text_span = chunks[-1].end_pos - chunks[0].start_pos
            overlap_percentage = ((total_chars - text_span) / total_chars * 100) if total_chars > 0 else 0.0
        else:
            overlap_percentage = 0.0
        
        stats = {
            "total_chunks": len(chunks),
            "avg_token_count": total_tokens / len(chunks),
            "avg_sentence_count": total_sentences / len(chunks),
            "avg_char_count": total_chars / len(chunks),
            "min_token_count": min(token_counts),
            "max_token_count": max(token_counts),
            "total_tokens": total_tokens,
            "total_sentences": total_sentences,
            "total_chars": total_chars,
            "overlap_percentage": round(overlap_percentage, 2),
            "configured_chunk_size": self.chunk_size,
            "configured_overlap": self.overlap
        }
        
        self.logger.info(f"Chunk statistics: {stats}")
        return stats


# Convenience function for quick chunking
def chunk_text(
    text: str,
    chunk_size: int = 512,
    overlap: int = 50,
    source: str = "unknown"
) -> List[TextChunk]:
    """
    Convenience function to chunk text without creating a config object.
    
    Args:
        text: Text to chunk
        chunk_size: Maximum tokens per chunk
        overlap: Number of tokens to overlap between chunks
        source: Source identifier
        
    Returns:
        List of TextChunk objects
    """
    config = ExtractionConfig(chunk_size=chunk_size, chunk_overlap=overlap)
    chunker = TextChunker(config)
    return chunker.chunk_text(text, source=source)

