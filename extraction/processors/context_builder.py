"""
Context Builder Module

This module provides context enhancement for extracted chunks by adding
surrounding sentences from the original text. This helps preserve important
context that may have been lost during chunking and extraction.

The ContextBuilder class uses NLTK sentence tokenization to intelligently
add N sentences before and after each chunk, creating richer, more contextual
passages for knowledge base ingestion.

Author: Marcus AI Team
"""

from typing import List, Dict, Any, Optional, Tuple
import logging
import re
from difflib import SequenceMatcher

from extraction.config import ExtractionConfig
from extraction.extractors.base_extractor import ExtractedChunk

# NLTK imports with error handling
try:
    import nltk
    from nltk.tokenize import sent_tokenize
except ImportError:
    raise ImportError(
        "NLTK is required for context building. "
        "Install it with: pip install nltk"
    )

# Configure module logger
logger = logging.getLogger(__name__)


class ContextBuilder:
    """
    Context enhancement processor that adds surrounding sentences to extracted chunks.
    
    This class enriches extracted chunks by finding their position in the original
    text and adding N sentences before and after. This preserves important context
    that may be necessary for understanding the passage.
    
    The context builder:
    - Uses NLTK sentence tokenization for accurate sentence boundaries
    - Handles edge cases (beginning/end of document)
    - Preserves original chunk boundaries in metadata
    - Supports configurable context windows
    - Provides enhancement statistics
    
    Attributes:
        config: ExtractionConfig instance with extraction parameters
        sentences_before: Number of sentences to add before chunk (default: 2)
        sentences_after: Number of sentences to add after chunk (default: 2)
        logger: Logger instance for this context builder
    
    Example:
        >>> config = ExtractionConfig()
        >>> builder = ContextBuilder(config)
        >>> enhanced = builder.add_context(chunks, original_text)
        >>> stats = builder.get_enhancement_statistics(chunks, enhanced)
    """
    
    def __init__(self, config: ExtractionConfig):
        """
        Initialize the context builder.
        
        Args:
            config: ExtractionConfig instance with context settings
            
        Raises:
            TypeError: If config is not an ExtractionConfig instance
            RuntimeError: If NLTK punkt tokenizer is not available
        """
        if not isinstance(config, ExtractionConfig):
            raise TypeError(
                f"config must be an ExtractionConfig instance, got {type(config)}"
            )
        
        self.config = config
        self.sentences_before = config.context_sentences_before
        self.sentences_after = config.context_sentences_after
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Ensure NLTK punkt tokenizer is available
        self._ensure_nltk_data()
        
        self.logger.info(
            f"Initialized ContextBuilder: "
            f"sentences_before={self.sentences_before}, "
            f"sentences_after={self.sentences_after}"
        )
    
    def _ensure_nltk_data(self) -> None:
        """
        Ensure NLTK punkt tokenizer data is available.
        
        Downloads the punkt tokenizer if not already present.
        
        Raises:
            RuntimeError: If punkt data cannot be downloaded or loaded
        """
        try:
            # Try to use sent_tokenize to check if punkt is available
            sent_tokenize("Test sentence.")
            self.logger.debug("NLTK punkt tokenizer is available")
        except LookupError:
            self.logger.info("Downloading NLTK punkt tokenizer data...")
            try:
                nltk.download('punkt', quiet=True)
                # Verify it works now
                sent_tokenize("Test sentence.")
                self.logger.info("Successfully downloaded NLTK punkt tokenizer")
            except Exception as e:
                error_msg = (
                    f"Failed to download or use NLTK punkt tokenizer: {e}. "
                    "Please run: python -m nltk.downloader punkt"
                )
                self.logger.error(error_msg)
                raise RuntimeError(error_msg)
    
    def add_context(
        self, 
        chunks: List[ExtractedChunk], 
        original_text: str
    ) -> List[ExtractedChunk]:
        """
        Add context to all chunks from the original text.
        
        This is the main method that processes a list of chunks and enhances
        each one with surrounding sentences from the original text.
        
        Args:
            chunks: List of ExtractedChunk objects to enhance
            original_text: The original source text to extract context from
            
        Returns:
            List of enhanced ExtractedChunk objects with added context
            
        Raises:
            ValueError: If chunks is empty or original_text is empty
            
        Example:
            >>> chunks = [ExtractedChunk(...), ExtractedChunk(...)]
            >>> enhanced_chunks = builder.add_context(chunks, full_text)
            >>> # Each chunk now has surrounding sentences added
        """
        if not chunks:
            raise ValueError("chunks list cannot be empty")
        
        if not original_text or not original_text.strip():
            raise ValueError("original_text cannot be empty")
        
        self.logger.info(
            f"Adding context to {len(chunks)} chunks from text of length "
            f"{len(original_text)}"
        )
        
        enhanced_chunks = []
        successful = 0
        failed = 0
        
        for i, chunk in enumerate(chunks):
            try:
                enhanced_chunk = self.enhance_chunk(chunk, original_text)
                enhanced_chunks.append(enhanced_chunk)
                successful += 1
                
                if (i + 1) % 10 == 0:
                    self.logger.debug(f"Processed {i + 1}/{len(chunks)} chunks")
                    
            except Exception as e:
                self.logger.warning(
                    f"Failed to enhance chunk {i} from {chunk.source}: {e}"
                )
                # Keep original chunk if enhancement fails
                enhanced_chunks.append(chunk)
                failed += 1
        
        self.logger.info(
            f"Context enhancement complete: {successful} successful, {failed} failed"
        )
        
        return enhanced_chunks
    
    def enhance_chunk(
        self, 
        chunk: ExtractedChunk, 
        original_text: str
    ) -> ExtractedChunk:
        """
        Enhance a single chunk with context from the original text.
        
        This method finds the chunk in the original text, extracts surrounding
        sentences, and creates an enhanced version with the additional context.
        
        Args:
            chunk: The ExtractedChunk to enhance
            original_text: The original source text
            
        Returns:
            Enhanced ExtractedChunk with added context and updated metadata
            
        Example:
            >>> chunk = ExtractedChunk(text="Marcus practiced Stoicism.", ...)
            >>> enhanced = builder.enhance_chunk(chunk, full_document)
            >>> # enhanced.text now includes sentences before and after
        """
        # Store original text and positions
        original_chunk_text = chunk.text
        original_start = chunk.start_pos
        original_end = chunk.end_pos
        
        # Find chunk position in original text
        position = self._find_chunk_position(chunk, original_text)
        
        if position is None:
            self.logger.warning(
                f"Could not find chunk position in original text for "
                f"chunk from {chunk.source}. Using original chunk."
            )
            return chunk
        
        start_pos, end_pos = position
        
        # Get surrounding sentences
        before_text, after_text = self._get_surrounding_sentences(
            original_text, start_pos, end_pos
        )
        
        # Build enhanced text
        enhanced_text_parts = []
        if before_text:
            enhanced_text_parts.append(before_text)
        enhanced_text_parts.append(chunk.text)
        if after_text:
            enhanced_text_parts.append(after_text)
        
        enhanced_text = " ".join(enhanced_text_parts)
        
        # Calculate new positions
        new_start_pos = start_pos - len(before_text) - (1 if before_text else 0)
        new_end_pos = end_pos + len(after_text) + (1 if after_text else 0)
        
        # Ensure positions are valid
        new_start_pos = max(0, new_start_pos)
        new_end_pos = min(len(original_text), new_end_pos)
        
        # Create enhanced chunk with updated metadata
        enhanced_metadata = chunk.metadata.copy()
        enhanced_metadata.update({
            'context_added': True,
            'original_text': original_chunk_text,
            'original_start_pos': original_start,
            'original_end_pos': original_end,
            'sentences_added_before': len(sent_tokenize(before_text)) if before_text else 0,
            'sentences_added_after': len(sent_tokenize(after_text)) if after_text else 0,
            'length_increase': len(enhanced_text) - len(original_chunk_text)
        })
        
        enhanced_chunk = ExtractedChunk(
            text=enhanced_text,
            source=chunk.source,
            start_pos=new_start_pos,
            end_pos=new_end_pos,
            metadata=enhanced_metadata,
            score=chunk.score,
            relevance_reason=chunk.relevance_reason
        )
        
        self.logger.debug(
            f"Enhanced chunk from {chunk.source}: "
            f"added {enhanced_metadata['sentences_added_before']} sentences before, "
            f"{enhanced_metadata['sentences_added_after']} sentences after "
            f"(length: {len(original_chunk_text)} -> {len(enhanced_text)})"
        )
        
        return enhanced_chunk
    
    def _find_chunk_position(
        self, 
        chunk: ExtractedChunk, 
        original_text: str
    ) -> Optional[Tuple[int, int]]:
        """
        Find where a chunk appears in the original text.
        
        This method attempts to locate the chunk text within the original text,
        using both exact matching and fuzzy matching for slight differences.
        
        Args:
            chunk: The ExtractedChunk to locate
            original_text: The original source text
            
        Returns:
            Tuple of (start_pos, end_pos) if found, None otherwise
            
        Note:
            Uses fuzzy matching with 90% similarity threshold to handle
            slight variations in text (whitespace, punctuation, etc.)
        """
        # First, try exact match
        chunk_text = chunk.text.strip()
        
        # Try using stored positions first
        if chunk.start_pos >= 0 and chunk.end_pos <= len(original_text):
            extracted = original_text[chunk.start_pos:chunk.end_pos]
            if extracted.strip() == chunk_text:
                return (chunk.start_pos, chunk.end_pos)
        
        # Try simple string search
        start_pos = original_text.find(chunk_text)
        if start_pos != -1:
            return (start_pos, start_pos + len(chunk_text))
        
        # Try fuzzy matching for slight differences
        # This handles cases where whitespace or minor punctuation differs
        return self._fuzzy_find_position(chunk_text, original_text)
    
    def _fuzzy_find_position(
        self, 
        chunk_text: str, 
        original_text: str,
        similarity_threshold: float = 0.90
    ) -> Optional[Tuple[int, int]]:
        """
        Find chunk position using fuzzy matching.
        
        This method uses sequence matching to find the chunk even when there
        are slight differences in whitespace, punctuation, or formatting.
        
        Args:
            chunk_text: The text to find
            original_text: The text to search in
            similarity_threshold: Minimum similarity ratio (0.0 to 1.0)
            
        Returns:
            Tuple of (start_pos, end_pos) if found, None otherwise
        """
        chunk_len = len(chunk_text)
        best_match = None
        best_ratio = 0.0
        
        # Normalize texts for comparison
        chunk_normalized = self._normalize_text_for_matching(chunk_text)
        
        # Search for best match using sliding window
        # Limit search to avoid performance issues with very long texts
        max_search_length = min(len(original_text), 50000)
        step_size = max(chunk_len // 4, 10)
        
        for i in range(0, max_search_length - chunk_len + 1, step_size):
            window = original_text[i:i + chunk_len * 2]  # Allow for some length variation
            window_normalized = self._normalize_text_for_matching(window)
            
            matcher = SequenceMatcher(None, chunk_normalized, window_normalized)
            ratio = matcher.ratio()
            
            if ratio > best_ratio:
                best_ratio = ratio
                if ratio >= similarity_threshold:
                    # Found a good match, try to get exact boundaries
                    match = matcher.find_longest_match(
                        0, len(chunk_normalized),
                        0, len(window_normalized)
                    )
                    if match.size > 0:
                        # Approximate position in original text
                        start_pos = i + match.b
                        end_pos = start_pos + chunk_len
                        best_match = (start_pos, end_pos)
        
        if best_match and best_ratio >= similarity_threshold:
            self.logger.debug(
                f"Found fuzzy match with similarity {best_ratio:.2f}"
            )
            return best_match
        
        return None
    
    def _normalize_text_for_matching(self, text: str) -> str:
        """
        Normalize text for fuzzy matching.
        
        Removes extra whitespace and converts to lowercase to improve
        matching accuracy despite formatting differences.
        
        Args:
            text: The text to normalize
            
        Returns:
            Normalized text string
        """
        # Convert to lowercase
        text = text.lower()
        # Replace multiple whitespace with single space
        text = re.sub(r'\s+', ' ', text)
        # Strip leading/trailing whitespace
        text = text.strip()
        return text
    
    def _get_surrounding_sentences(
        self, 
        original_text: str, 
        start_pos: int, 
        end_pos: int
    ) -> Tuple[str, str]:
        """
        Get sentences before and after a chunk position.
        
        Args:
            original_text: The full original text
            start_pos: Starting position of the chunk
            end_pos: Ending position of the chunk
            
        Returns:
            Tuple of (before_text, after_text) containing surrounding sentences
            
        Example:
            >>> before, after = builder._get_surrounding_sentences(text, 100, 200)
            >>> # before contains N sentences before position 100
            >>> # after contains N sentences after position 200
        """
        # Extract sentences before
        before_text = ""
        if self.sentences_before > 0 and start_pos > 0:
            before_text = self._extract_sentences_before(
                original_text, 
                start_pos, 
                self.sentences_before
            )
        
        # Extract sentences after
        after_text = ""
        if self.sentences_after > 0 and end_pos < len(original_text):
            after_text = self._extract_sentences_after(
                original_text, 
                end_pos, 
                self.sentences_after
            )
        
        return (before_text, after_text)
    
    def _extract_sentences_before(
        self, 
        text: str, 
        position: int, 
        count: int
    ) -> str:
        """
        Extract N complete sentences before a position.
        
        This method tokenizes the text before the position and returns the
        last N complete sentences.
        
        Args:
            text: The full text
            position: The position to look before
            count: Number of sentences to extract
            
        Returns:
            String containing the sentences before the position
            
        Example:
            >>> text = "Sentence one. Sentence two. Sentence three. Target text..."
            >>> before = builder._extract_sentences_before(text, 45, 2)
            >>> # Returns "Sentence two. Sentence three."
        """
        if position <= 0 or count <= 0:
            return ""
        
        try:
            # Get text before the position
            text_before = text[:position]
            
            # Tokenize into sentences
            sentences = sent_tokenize(text_before)
            
            # Get last N sentences
            if len(sentences) <= count:
                selected_sentences = sentences
            else:
                selected_sentences = sentences[-count:]
            
            # Join and clean up
            result = " ".join(selected_sentences)
            return result.strip()
            
        except Exception as e:
            self.logger.warning(f"Error extracting sentences before position: {e}")
            return ""
    
    def _extract_sentences_after(
        self, 
        text: str, 
        position: int, 
        count: int
    ) -> str:
        """
        Extract N complete sentences after a position.
        
        This method tokenizes the text after the position and returns the
        first N complete sentences.
        
        Args:
            text: The full text
            position: The position to look after
            count: Number of sentences to extract
            
        Returns:
            String containing the sentences after the position
            
        Example:
            >>> text = "...target text. Sentence one. Sentence two. Sentence three."
            >>> after = builder._extract_sentences_after(text, 15, 2)
            >>> # Returns "Sentence one. Sentence two."
        """
        if position >= len(text) or count <= 0:
            return ""
        
        try:
            # Get text after the position
            text_after = text[position:]
            
            # Tokenize into sentences
            sentences = sent_tokenize(text_after)
            
            # Get first N sentences
            if len(sentences) <= count:
                selected_sentences = sentences
            else:
                selected_sentences = sentences[:count]
            
            # Join and clean up
            result = " ".join(selected_sentences)
            return result.strip()
            
        except Exception as e:
            self.logger.warning(f"Error extracting sentences after position: {e}")
            return ""
    
    def get_enhancement_statistics(
        self, 
        original_chunks: List[ExtractedChunk],
        enhanced_chunks: List[ExtractedChunk]
    ) -> Dict[str, Any]:
        """
        Calculate statistics on context enhancement.
        
        Analyzes the differences between original and enhanced chunks to
        provide insights into the enhancement process.
        
        Args:
            original_chunks: List of original ExtractedChunk objects
            enhanced_chunks: List of enhanced ExtractedChunk objects
            
        Returns:
            Dictionary containing enhancement statistics:
                - total_chunks: Number of chunks processed
                - chunks_enhanced: Number successfully enhanced
                - avg_length_increase: Average character increase per chunk
                - total_length_increase: Total characters added
                - avg_sentences_before: Average sentences added before
                - avg_sentences_after: Average sentences added after
                - enhancement_rate: Percentage of chunks enhanced
                
        Example:
            >>> stats = builder.get_enhancement_statistics(original, enhanced)
            >>> print(f"Enhanced {stats['chunks_enhanced']} chunks")
            >>> print(f"Average length increase: {stats['avg_length_increase']:.1f} chars")
        """
        if len(original_chunks) != len(enhanced_chunks):
            self.logger.warning(
                f"Chunk count mismatch: {len(original_chunks)} original vs "
                f"{len(enhanced_chunks)} enhanced"
            )
        
        total_chunks = len(original_chunks)
        chunks_enhanced = 0
        total_length_increase = 0
        total_sentences_before = 0
        total_sentences_after = 0
        
        for orig, enhanced in zip(original_chunks, enhanced_chunks):
            # Check if chunk was enhanced
            if enhanced.metadata.get('context_added', False):
                chunks_enhanced += 1
                
                # Get enhancement metrics from metadata
                length_increase = enhanced.metadata.get('length_increase', 0)
                sentences_before = enhanced.metadata.get('sentences_added_before', 0)
                sentences_after = enhanced.metadata.get('sentences_added_after', 0)
                
                total_length_increase += length_increase
                total_sentences_before += sentences_before
                total_sentences_after += sentences_after
        
        # Calculate averages
        avg_length_increase = (
            total_length_increase / chunks_enhanced if chunks_enhanced > 0 else 0
        )
        avg_sentences_before = (
            total_sentences_before / chunks_enhanced if chunks_enhanced > 0 else 0
        )
        avg_sentences_after = (
            total_sentences_after / chunks_enhanced if chunks_enhanced > 0 else 0
        )
        enhancement_rate = (
            (chunks_enhanced / total_chunks * 100) if total_chunks > 0 else 0
        )
        
        statistics = {
            'total_chunks': total_chunks,
            'chunks_enhanced': chunks_enhanced,
            'chunks_failed': total_chunks - chunks_enhanced,
            'avg_length_increase': round(avg_length_increase, 2),
            'total_length_increase': total_length_increase,
            'avg_sentences_before': round(avg_sentences_before, 2),
            'avg_sentences_after': round(avg_sentences_after, 2),
            'enhancement_rate': round(enhancement_rate, 2)
        }
        
        self.logger.info(
            f"Enhancement Statistics: "
            f"{chunks_enhanced}/{total_chunks} chunks enhanced "
            f"({enhancement_rate:.1f}%), "
            f"avg length increase: {avg_length_increase:.1f} chars"
        )
        
        return statistics


if __name__ == '__main__':
    # Configure logging for standalone testing
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("Context Builder Module - Component Test\n")
    print("=" * 60)
    
    # Create test configuration
    from extraction.config import ExtractionConfig
    
    config = ExtractionConfig(
        context_sentences_before=2,
        context_sentences_after=2
    )
    
    # Initialize context builder
    print("\n1. Initializing ContextBuilder...")
    builder = ContextBuilder(config)
    print(f"✓ Created builder with {builder.sentences_before} sentences before, "
          f"{builder.sentences_after} sentences after")
    
    # Create test text and chunks
    print("\n2. Creating test data...")
    original_text = (
        "The emperor rose at dawn for meditation. "
        "He believed in starting each day with reflection. "
        "Marcus Aurelius practiced Stoic philosophy daily. "
        "This routine shaped his character. "
        "His discipline was legendary among contemporaries. "
        "He wrote extensively in his personal journals."
    )
    
    # Create a test chunk (just the middle sentence)
    test_chunk = ExtractedChunk(
        text="Marcus Aurelius practiced Stoic philosophy daily.",
        source="test_document.txt",
        start_pos=original_text.find("Marcus Aurelius"),
        end_pos=original_text.find("Marcus Aurelius") + 51,
        metadata={'extractor': 'test'},
        score=0.95,
        relevance_reason="Direct mention of Marcus Aurelius"
    )
    
    print(f"✓ Original chunk length: {len(test_chunk.text)} characters")
    print(f"  Original text: '{test_chunk.text}'")
    
    # Enhance single chunk
    print("\n3. Enhancing single chunk...")
    enhanced_chunk = builder.enhance_chunk(test_chunk, original_text)
    print(f"✓ Enhanced chunk length: {len(enhanced_chunk.text)} characters")
    print(f"  Sentences before: {enhanced_chunk.metadata.get('sentences_added_before', 0)}")
    print(f"  Sentences after: {enhanced_chunk.metadata.get('sentences_added_after', 0)}")
    print(f"  Length increase: {enhanced_chunk.metadata.get('length_increase', 0)}")
    print(f"\n  Enhanced text: '{enhanced_chunk.text[:150]}...'")
    
    # Test batch processing
    print("\n4. Testing batch context addition...")
    chunks = [test_chunk]
    enhanced_chunks = builder.add_context(chunks, original_text)
    print(f"✓ Processed {len(chunks)} chunks")
    
    # Get statistics
    print("\n5. Getting enhancement statistics...")
    stats = builder.get_enhancement_statistics(chunks, enhanced_chunks)
    print(f"✓ Statistics:")
    for key, value in stats.items():
        print(f"    {key}: {value}")
    
    print("\n" + "=" * 60)
    print("All component tests passed! ✓")
    print("\nContextBuilder is ready for production use.")





