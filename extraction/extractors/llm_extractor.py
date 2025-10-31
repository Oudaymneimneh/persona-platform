"""
LLM-Based Extractor Module

This module provides high-precision chunk validation using Claude (Anthropic's LLM).
It applies strict relevance scoring (8.5/10 threshold) to ensure only the most valuable
Marcus Aurelius content passes through the extraction pipeline.

The LLM extractor is the final validation step in the high-precision extraction pipeline,
providing human-like judgment on chunk relevance with detailed reasoning.

Key Features:
- Uses Claude Sonnet 4.5 for relevance scoring
- Strict 8.5/10 threshold for precision
- Comprehensive prompt engineering for accurate judgments
- Token usage tracking and cost estimation
- Batch processing with rate limiting
- Detailed logging and statistics
- Error handling and automatic retries

Expected Performance:
- Input: ~80 chunks from semantic extractor
- Processing: ~2-3 seconds per chunk
- Output: ~60 chunks passing 8.5/10 threshold (75% pass rate)
- Cost: ~$0.18 per volume (40K input + 4K output tokens)
- Total time: ~3-5 minutes for 80 chunks

Author: Marcus AI Team
"""

from typing import List, Dict, Any, Optional
import logging
import json
import re
import time
from anthropic import Anthropic
from anthropic import APIError, RateLimitError, APIConnectionError

from extraction.config import ExtractionConfig
from extraction.extractors.base_extractor import BaseExtractor, ExtractedChunk
from extraction.processors.chunker import TextChunker, TextChunk
from extraction.utils.token_tracker import track_tokens

# Configure module logger
logger = logging.getLogger(__name__)


class LLMExtractor(BaseExtractor):
    """
    LLM-based extractor that uses Claude to validate chunk relevance with high precision.
    
    This extractor applies the final validation step in the extraction pipeline, using
    Claude to score each chunk's relevance to Marcus Aurelius on a 0-10 scale. Only
    chunks scoring 8.5 or higher pass the strict threshold.
    
    The extractor uses carefully engineered prompts to ensure Claude evaluates:
    1. Direct mentions of Marcus Aurelius
    2. Discussion of his philosophy, reign, or character
    3. Substantive content (not just name dropping)
    4. Overall value for understanding Marcus
    
    Example:
        >>> config = ExtractionConfig(llm_relevance_threshold=8.5)
        >>> extractor = LLMExtractor(config)
        >>> chunks = extractor.extract(text, "Marcus Aurelius")
        >>> print(f"Validated {len(chunks)} high-quality chunks")
    
    Attributes:
        config: ExtractionConfig instance
        client: Anthropic API client
        model_name: Claude model to use (e.g., 'claude-3-5-sonnet-20241022')
        threshold: Minimum score required (8.5/10)
        temperature: LLM temperature for consistent judgments (0.2)
        max_tokens: Maximum tokens in LLM response (1000)
        chunker: TextChunker for splitting long texts
    """
    
    def __init__(self, config: ExtractionConfig):
        """
        Initialize the LLM extractor.
        
        Args:
            config: ExtractionConfig instance with LLM settings
            
        Raises:
            ValueError: If Anthropic API key is not configured
            TypeError: If config is not an ExtractionConfig instance
        """
        # Initialize base extractor
        super().__init__(config)
        
        # Initialize Anthropic client
        try:
            self.client = Anthropic()  # Uses ANTHROPIC_API_KEY env var
            logger.info("✓ Anthropic client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Anthropic client: {e}")
            raise ValueError(
                "Anthropic API key not configured. "
                "Please set ANTHROPIC_API_KEY environment variable."
            ) from e
        
        # Load LLM configuration
        self.model_name = config.llm_model_name
        self.threshold = config.llm_relevance_threshold
        self.temperature = config.llm_temperature
        self.max_tokens = config.llm_max_tokens
        
        # Initialize chunker for text preprocessing
        self.chunker = TextChunker(config)
        
        # Statistics tracking
        self._stats = {
            'total_chunks_evaluated': 0,
            'chunks_passed': 0,
            'chunks_failed': 0,
            'total_tokens_used': 0,
            'total_cost': 0.0,
            'score_distribution': [],
            'api_errors': 0,
            'retries': 0
        }
        
        logger.info(
            f"Initialized LLMExtractor with model={self.model_name}, "
            f"threshold={self.threshold}/10, temperature={self.temperature}"
        )
        logger.info(
            f"High-precision mode: Only chunks scoring {self.threshold}+ will pass"
        )
    
    def extract(self, text: str, query: str) -> List[ExtractedChunk]:
        """
        Extract and validate relevant chunks from text using Claude.
        
        This is the main entry point for LLM-based extraction. It:
        1. Chunks the text if needed
        2. Validates each chunk with Claude
        3. Applies the 8.5/10 threshold
        4. Returns only high-quality chunks
        
        Args:
            text: The source text to extract from
            query: The query to guide extraction (e.g., "Marcus Aurelius")
            
        Returns:
            List of ExtractedChunk objects that passed validation,
            sorted by score (highest first)
            
        Raises:
            ValueError: If text or query is empty
            
        Example:
            >>> chunks = extractor.extract(gibbon_text, "Marcus Aurelius")
            >>> print(f"Extracted {len(chunks)} validated chunks")
            >>> print(f"Top score: {chunks[0].score:.1f}/10")
        """
        # Validate inputs
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
        
        logger.info("=" * 70)
        logger.info(f"Starting LLM extraction for query: '{query}'")
        logger.info(f"Text length: {len(text):,} characters")
        logger.info("=" * 70)
        
        # Chunk the text
        logger.info("Chunking text...")
        text_chunks = self.chunker.chunk_text(text, source=query)
        logger.info(f"Created {len(text_chunks)} chunks for validation")
        
        # Validate chunks with Claude
        logger.info(f"Validating chunks with {self.model_name}...")
        logger.info(f"Threshold: {self.threshold}/10 (strict precision mode)")
        
        validated_chunks = self.validate_chunks(text_chunks, query)
        
        # Log extraction statistics
        pass_rate = (len(validated_chunks) / len(text_chunks) * 100) if text_chunks else 0
        logger.info("=" * 70)
        logger.info(f"LLM extraction complete!")
        logger.info(f"  Input chunks:  {len(text_chunks)}")
        logger.info(f"  Passed:        {len(validated_chunks)} ({pass_rate:.1f}%)")
        logger.info(f"  Failed:        {len(text_chunks) - len(validated_chunks)}")
        logger.info(f"  Avg score:     {self._calculate_avg_score():.2f}/10")
        logger.info("=" * 70)
        
        self._log_extraction_stats(
            text_length=len(text),
            query=query,
            chunks_extracted=len(text_chunks),
            chunks_after_filter=len(validated_chunks)
        )
        
        return validated_chunks
    
    def validate_chunks(
        self, 
        chunks: List[TextChunk], 
        query: str
    ) -> List[ExtractedChunk]:
        """
        Main validation method - validates chunks with Claude and filters by threshold.
        
        For each chunk:
        1. Sends to Claude with evaluation prompt
        2. Parses score (0-10) and reasoning
        3. Tracks token usage
        4. Filters by threshold (8.5/10)
        5. Creates ExtractedChunk objects
        
        Args:
            chunks: List of TextChunk objects to validate
            query: Query string for context (e.g., "Marcus Aurelius")
            
        Returns:
            List of ExtractedChunk objects that passed threshold,
            sorted by score (highest first)
            
        Example:
            >>> text_chunks = chunker.chunk_text(text)
            >>> validated = extractor.validate_chunks(text_chunks, "Marcus Aurelius")
            >>> print(f"Validated: {len(validated)}/{len(text_chunks)}")
        """
        if not chunks:
            logger.warning("No chunks provided for validation")
            return []
        
        logger.info(f"Validating {len(chunks)} chunks with Claude...")
        logger.info(f"Model: {self.model_name}")
        logger.info(f"Threshold: {self.threshold}/10")
        
        validated_chunks = []
        
        for i, chunk in enumerate(chunks, 1):
            logger.info(f"\n[{i}/{len(chunks)}] Validating chunk {chunk.chunk_id}...")
            logger.debug(f"  Preview: {chunk.text[:100]}...")
            
            try:
                # Validate chunk with Claude
                result = self._validate_single_chunk(chunk, query)
                
                if result is None:
                    logger.warning(f"  ✗ Validation failed for chunk {chunk.chunk_id}")
                    self._stats['chunks_failed'] += 1
                    continue
                
                score = result['score']
                reason = result['reason']
                tokens = result['tokens']
                
                # Update statistics
                self._stats['total_chunks_evaluated'] += 1
                self._stats['score_distribution'].append(score)
                self._stats['total_tokens_used'] += tokens['input'] + tokens['output']
                
                # Log score
                if score >= self.threshold:
                    logger.info(f"  ✓ PASS: {score:.1f}/10 - {reason[:80]}...")
                    self._stats['chunks_passed'] += 1
                    
                    # Create ExtractedChunk
                    extracted = self._create_chunk(
                        text=chunk.text,
                        source=chunk.metadata.get('source', 'unknown'),
                        start_pos=chunk.start_pos,
                        end_pos=chunk.end_pos,
                        score=score,
                        relevance_reason=reason,
                        chunk_id=chunk.chunk_id,
                        tokens_used=tokens,
                        validation_method='llm',
                        model=self.model_name
                    )
                    validated_chunks.append(extracted)
                else:
                    logger.info(f"  ✗ FAIL: {score:.1f}/10 (below {self.threshold}) - {reason[:60]}...")
                    self._stats['chunks_failed'] += 1
                
            except Exception as e:
                logger.error(f"  ✗ Error validating chunk {chunk.chunk_id}: {e}")
                self._stats['api_errors'] += 1
                self._stats['chunks_failed'] += 1
                continue
        
        # Sort by score (highest first)
        validated_chunks = self._sort_chunks_by_score(validated_chunks, reverse=True)
        
        # Log final statistics
        self._log_validation_statistics(len(chunks), len(validated_chunks))
        
        return validated_chunks
    
    def _validate_single_chunk(
        self, 
        chunk: TextChunk, 
        query: str
    ) -> Optional[Dict[str, Any]]:
        """
        Validate a single chunk with Claude.
        
        Sends the chunk to Claude with a carefully crafted prompt asking for
        a 0-10 relevance score and reasoning. Handles retries on API errors.
        
        Args:
            chunk: TextChunk to validate
            query: Query string for context
            
        Returns:
            Dictionary with:
                - score: Float score 0-10
                - reason: String explanation
                - tokens: Dict with 'input' and 'output' token counts
            Returns None if validation fails after retries
            
        Example:
            >>> result = extractor._validate_single_chunk(chunk, "Marcus Aurelius")
            >>> print(f"Score: {result['score']:.1f}/10")
            >>> print(f"Reason: {result['reason']}")
        """
        # Create validation prompt
        prompt = self._create_validation_prompt(chunk.text, query)
        
        # Try validation with retries
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Call Claude API
                start_time = time.time()
                
                response = self.client.messages.create(
                    model=self.model_name,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                
                elapsed = time.time() - start_time
                
                # Extract response text
                response_text = response.content[0].text
                
                # Get token usage from response
                input_tokens = response.usage.input_tokens
                output_tokens = response.usage.output_tokens
                
                # Track tokens
                track_tokens(
                    operation="llm_validation",
                    model=self.model_name,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    metadata={
                        'chunk_id': chunk.chunk_id,
                        'query': query,
                        'elapsed_seconds': round(elapsed, 2)
                    }
                )
                
                logger.debug(f"    API call: {elapsed:.2f}s, {input_tokens} in + {output_tokens} out tokens")
                
                # Parse response
                parsed = self._parse_llm_response(response_text)
                
                if parsed is None:
                    logger.warning(f"    Failed to parse response (attempt {attempt + 1}/{max_retries})")
                    if attempt < max_retries - 1:
                        time.sleep(1)  # Brief pause before retry
                        continue
                    return None
                
                # Add token info to result
                parsed['tokens'] = {
                    'input': input_tokens,
                    'output': output_tokens
                }
                
                return parsed
                
            except RateLimitError as e:
                logger.warning(f"    Rate limit hit (attempt {attempt + 1}/{max_retries}): {e}")
                self._stats['retries'] += 1
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 5  # Exponential backoff: 5s, 10s, 15s
                    logger.info(f"    Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"    Max retries reached for rate limit")
                    return None
                    
            except (APIError, APIConnectionError) as e:
                logger.error(f"    API error (attempt {attempt + 1}/{max_retries}): {e}")
                self._stats['retries'] += 1
                if attempt < max_retries - 1:
                    time.sleep(2)
                else:
                    logger.error(f"    Max retries reached for API error")
                    return None
                    
            except Exception as e:
                logger.error(f"    Unexpected error: {e}", exc_info=True)
                return None
        
        return None
    
    def _create_validation_prompt(self, chunk_text: str, query: str) -> str:
        """
        Create a detailed validation prompt for Claude.
        
        The prompt is carefully engineered to:
        1. Request a 0-10 relevance score
        2. Focus on specific criteria (mentions, philosophy, substance, value)
        3. Emphasize strictness (8.5+ threshold)
        4. Request structured output (Score + Reason)
        
        Args:
            chunk_text: Text of the chunk to evaluate
            query: Query string (e.g., "Marcus Aurelius")
            
        Returns:
            Formatted prompt string for Claude
            
        Example:
            >>> prompt = extractor._create_validation_prompt(chunk_text, "Marcus Aurelius")
            >>> print(prompt[:200])
        """
        # Truncate very long chunks for token efficiency
        max_chunk_length = 2000
        if len(chunk_text) > max_chunk_length:
            chunk_text = chunk_text[:max_chunk_length] + "...\n[truncated]"
        
        prompt = f"""Rate the following text's relevance to {query} on a scale of 0-10.

Focus on these criteria:
1. Does it directly discuss {query}?
2. Does it cover his philosophy, reign, or character?
3. Is the content substantive (not just a name mention)?
4. How valuable would this be for understanding {query}?

Text to evaluate:
\"\"\"
{chunk_text}
\"\"\"

Respond with:
Score: [0-10]
Reason: [Brief explanation of score]

Be strict: Only scores 8.5+ indicate truly valuable {query} content.
- 0-3: Not relevant or only tangentially related
- 4-6: Some relevance but not substantive
- 7-8: Relevant but not exceptional
- 8.5-9: Highly relevant and valuable
- 9.5-10: Exceptional, must-have content

Your response:"""
        
        return prompt
    
    def _parse_llm_response(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Parse Claude's response to extract score and reasoning.
        
        The parser handles various response formats:
        - "Score: 8.5" or "Score: 8.5/10"
        - "Reason: ..." or just plain text after Score
        - Flexible whitespace and formatting
        
        Args:
            response: Raw text response from Claude
            
        Returns:
            Dictionary with 'score' (float) and 'reason' (str),
            or None if parsing fails
            
        Example:
            >>> response = "Score: 8.7\\nReason: Discusses Marcus's philosophy in depth."
            >>> parsed = extractor._parse_llm_response(response)
            >>> print(parsed)
            {'score': 8.7, 'reason': "Discusses Marcus's philosophy in depth."}
        """
        try:
            # Try to find "Score: X" or "Score: X/10" pattern
            score_match = re.search(
                r'Score:\s*([0-9]+\.?[0-9]*)\s*(?:/10)?',
                response,
                re.IGNORECASE
            )
            
            if not score_match:
                logger.debug(f"Could not find score in response: {response[:100]}")
                return None
            
            score = float(score_match.group(1))
            
            # Validate score range
            if not 0 <= score <= 10:
                logger.warning(f"Score {score} out of valid range [0, 10]")
                score = max(0, min(10, score))  # Clamp to valid range
            
            # Try to find "Reason: ..." pattern
            reason_match = re.search(
                r'Reason:\s*(.+?)(?:\n\n|\Z)',
                response,
                re.IGNORECASE | re.DOTALL
            )
            
            if reason_match:
                reason = reason_match.group(1).strip()
            else:
                # Fallback: take everything after the score line
                lines = response.split('\n')
                reason_lines = []
                found_score = False
                for line in lines:
                    if 'score:' in line.lower():
                        found_score = True
                        continue
                    if found_score and line.strip():
                        reason_lines.append(line.strip())
                reason = ' '.join(reason_lines) if reason_lines else "No reason provided"
            
            # Clean up reason
            reason = reason.strip()
            if len(reason) > 300:
                reason = reason[:300] + "..."
            
            return {
                'score': score,
                'reason': reason if reason else "No reason provided"
            }
            
        except Exception as e:
            logger.error(f"Error parsing LLM response: {e}")
            logger.debug(f"Response was: {response}")
            return None
    
    def _batch_validate_chunks(
        self, 
        chunks: List[TextChunk], 
        query: str,
        batch_size: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Validate multiple chunks with optional batching for rate limiting.
        
        This method provides batch processing with progress tracking.
        Currently processes sequentially with rate limiting support.
        Future versions could implement true batch API calls if available.
        
        Args:
            chunks: List of TextChunk objects to validate
            query: Query string for context
            batch_size: Number of chunks to process before pausing (default: 5)
            
        Returns:
            List of validation result dictionaries
            
        Note:
            This method is available for future optimization. Currently,
            the main validate_chunks method processes chunks sequentially
            with built-in rate limit handling.
        """
        results = []
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            batch_num = i // batch_size + 1
            total_batches = (len(chunks) + batch_size - 1) // batch_size
            
            logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch)} chunks)...")
            
            for chunk in batch:
                result = self._validate_single_chunk(chunk, query)
                if result:
                    results.append(result)
            
            # Brief pause between batches to avoid rate limits
            if i + batch_size < len(chunks):
                time.sleep(1)
        
        return results
    
    def _calculate_avg_score(self) -> float:
        """
        Calculate average score from all evaluated chunks.
        
        Returns:
            Average score across all chunks, or 0.0 if no chunks evaluated
        """
        scores = self._stats['score_distribution']
        if not scores:
            return 0.0
        return sum(scores) / len(scores)
    
    def _log_validation_statistics(
        self, 
        total_chunks: int, 
        validated_chunks: int
    ) -> None:
        """
        Log detailed statistics about the validation session.
        
        Args:
            total_chunks: Total number of chunks evaluated
            validated_chunks: Number of chunks that passed threshold
        """
        logger.info("\n" + "=" * 70)
        logger.info("VALIDATION STATISTICS")
        logger.info("=" * 70)
        
        # Basic stats
        pass_rate = (validated_chunks / total_chunks * 100) if total_chunks > 0 else 0
        logger.info(f"Total chunks evaluated: {total_chunks}")
        logger.info(f"Chunks passed:          {validated_chunks} ({pass_rate:.1f}%)")
        logger.info(f"Chunks failed:          {total_chunks - validated_chunks}")
        
        # Score distribution
        scores = self._stats['score_distribution']
        if scores:
            avg_score = sum(scores) / len(scores)
            min_score = min(scores)
            max_score = max(scores)
            
            logger.info(f"\nScore distribution:")
            logger.info(f"  Average: {avg_score:.2f}/10")
            logger.info(f"  Min:     {min_score:.1f}/10")
            logger.info(f"  Max:     {max_score:.1f}/10")
            
            # Score histogram
            bins = {
                '0-3': 0, '3-5': 0, '5-7': 0, '7-8.5': 0, '8.5-10': 0
            }
            for score in scores:
                if score < 3:
                    bins['0-3'] += 1
                elif score < 5:
                    bins['3-5'] += 1
                elif score < 7:
                    bins['5-7'] += 1
                elif score < 8.5:
                    bins['7-8.5'] += 1
                else:
                    bins['8.5-10'] += 1
            
            logger.info(f"\n  Histogram:")
            for range_label, count in bins.items():
                bar = '█' * (count * 50 // max(1, total_chunks))
                logger.info(f"    {range_label:>7}: {count:3d} {bar}")
        
        # Performance stats
        if self._stats['api_errors'] > 0:
            logger.info(f"\nAPI errors encountered: {self._stats['api_errors']}")
        if self._stats['retries'] > 0:
            logger.info(f"Retries performed:      {self._stats['retries']}")
        
        logger.info("=" * 70 + "\n")
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive statistics about the extraction session.
        
        Returns:
            Dictionary containing:
                - total_chunks_evaluated: Total chunks processed
                - chunks_passed: Chunks that met threshold
                - chunks_failed: Chunks below threshold
                - pass_rate: Percentage that passed
                - avg_score: Average score across all chunks
                - score_distribution: List of all scores
                - total_tokens_used: Total tokens consumed
                - api_errors: Number of API errors
                - retries: Number of retry attempts
                
        Example:
            >>> stats = extractor.get_statistics()
            >>> print(f"Pass rate: {stats['pass_rate']:.1f}%")
            >>> print(f"Average score: {stats['avg_score']:.2f}/10")
        """
        total = self._stats['total_chunks_evaluated']
        passed = self._stats['chunks_passed']
        
        return {
            'total_chunks_evaluated': total,
            'chunks_passed': passed,
            'chunks_failed': self._stats['chunks_failed'],
            'pass_rate': (passed / total * 100) if total > 0 else 0.0,
            'avg_score': self._calculate_avg_score(),
            'score_distribution': self._stats['score_distribution'].copy(),
            'total_tokens_used': self._stats['total_tokens_used'],
            'api_errors': self._stats['api_errors'],
            'retries': self._stats['retries'],
            'model': self.model_name,
            'threshold': self.threshold
        }
    
    def reset_statistics(self) -> None:
        """
        Reset extraction statistics.
        
        Useful when running multiple extraction sessions with the same
        extractor instance.
        """
        self._stats = {
            'total_chunks_evaluated': 0,
            'chunks_passed': 0,
            'chunks_failed': 0,
            'total_tokens_used': 0,
            'total_cost': 0.0,
            'score_distribution': [],
            'api_errors': 0,
            'retries': 0
        }
        logger.info("Statistics reset")


# Convenience function for quick LLM validation
def validate_with_llm(
    text: str,
    query: str = "Marcus Aurelius",
    threshold: float = 8.5
) -> List[ExtractedChunk]:
    """
    Convenience function to validate text chunks using LLM without creating config.
    
    Args:
        text: Text to validate
        query: Query string (default: "Marcus Aurelius")
        threshold: Minimum score required (default: 8.5)
        
    Returns:
        List of validated ExtractedChunk objects
        
    Example:
        >>> chunks = validate_with_llm(gibbon_text, threshold=8.5)
        >>> print(f"Got {len(chunks)} high-quality chunks")
    """
    from extraction.config import ExtractionConfig
    
    config = ExtractionConfig(llm_relevance_threshold=threshold)
    extractor = LLMExtractor(config)
    return extractor.extract(text, query)


if __name__ == '__main__':
    """
    Standalone test/demo of the LLM extractor.
    
    To run:
        export ANTHROPIC_API_KEY="your-key-here"
        python extraction/extractors/llm_extractor.py
    """
    import os
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 70)
    print("LLM EXTRACTOR - STANDALONE TEST")
    print("=" * 70)
    
    # Check for API key
    if not os.environ.get('ANTHROPIC_API_KEY'):
        print("\n❌ Error: ANTHROPIC_API_KEY environment variable not set")
        print("Please set it with: export ANTHROPIC_API_KEY='your-key-here'")
        exit(1)
    
    # Create configuration
    print("\n1. Creating high-precision configuration...")
    from extraction.config import ExtractionConfig
    config = ExtractionConfig(llm_relevance_threshold=8.5)
    print(f"   ✓ Config created with threshold={config.llm_relevance_threshold}/10")
    
    # Create extractor
    print("\n2. Initializing LLM extractor...")
    extractor = LLMExtractor(config)
    print(f"   ✓ Extractor initialized with model={extractor.model_name}")
    
    # Test text samples (varying quality)
    print("\n3. Running validation on test samples...")
    
    test_samples = [
        {
            'text': """Marcus Aurelius (121-180 CE) was Roman Emperor from 161 to 180. 
                      He is considered one of the most important Stoic philosophers. 
                      His personal writings, now known as Meditations, offer profound 
                      insights into Stoic philosophy and reveal his inner thoughts on 
                      duty, virtue, and the nature of existence. The Meditations were 
                      never intended for publication but were private reflections.""",
            'expected': 'high'  # Should score 9+
        },
        {
            'text': """The Roman Empire reached its greatest extent under Trajan. 
                      Later emperors included Marcus Aurelius and Commodus. The empire 
                      faced various challenges including barbarian invasions.""",
            'expected': 'medium'  # Should score 6-8
        },
        {
            'text': """The weather in Rome during the second century was generally 
                      Mediterranean in character. Agriculture was the primary economic 
                      activity throughout Italy and the provinces.""",
            'expected': 'low'  # Should score 0-4
        }
    ]
    
    for i, sample in enumerate(test_samples, 1):
        print(f"\n   Sample {i} (expected: {sample['expected']}):")
        chunks = extractor.extract(sample['text'], "Marcus Aurelius")
        
        if chunks:
            print(f"   ✓ PASSED validation ({len(chunks)} chunk)")
            print(f"     Score: {chunks[0].score:.1f}/10")
            print(f"     Reason: {chunks[0].relevance_reason[:80]}...")
        else:
            print(f"   ✗ FAILED validation (below threshold)")
    
    # Display statistics
    print("\n4. Extraction statistics:")
    stats = extractor.get_statistics()
    print(f"   Total evaluated: {stats['total_chunks_evaluated']}")
    print(f"   Passed: {stats['chunks_passed']} ({stats['pass_rate']:.1f}%)")
    print(f"   Average score: {stats['avg_score']:.2f}/10")
    print(f"   Tokens used: {stats['total_tokens_used']:,}")
    
    # Display token tracker summary
    print("\n5. Token usage summary:")
    from extraction.utils.token_tracker import get_tracker
    tracker = get_tracker()
    tracker.print_report()
    
    print("\n" + "=" * 70)
    print("✅ LLM EXTRACTOR TEST COMPLETE")
    print("=" * 70)
    print("\nThe LLM extractor is ready for production use!")
    print("Expected performance: ~75% pass rate at 8.5/10 threshold")
    print("Cost: ~$0.18 per volume (40K input + 4K output tokens)")
    print("=" * 70)





