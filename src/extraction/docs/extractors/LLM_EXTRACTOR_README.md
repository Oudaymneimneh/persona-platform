# LLM-Based Extractor

**High-Precision Chunk Validation Using Claude AI**

## Overview

The LLM Extractor is the final validation step in the Marcus AI extraction pipeline. It uses Claude (Anthropic's LLM) to score chunk relevance with human-like judgment, applying a strict 8.5/10 threshold to ensure only the highest-quality Marcus Aurelius content passes through.

## Key Features

✅ **High Precision Validation**
- Uses Claude Sonnet 4.5 for human-like relevance judgments
- Strict 8.5/10 threshold filters out marginal content
- Detailed reasoning provided for each score

✅ **Intelligent Prompt Engineering**
- Focused evaluation criteria (mentions, philosophy, substance, value)
- Clear scoring guidelines (0-10 scale with examples)
- Consistent, reproducible results (low temperature = 0.2)

✅ **Production-Ready Features**
- Token usage tracking and cost estimation
- Automatic retry logic for API errors
- Rate limit handling with exponential backoff
- Comprehensive statistics and logging
- Batch processing support

✅ **Cost Efficient**
- ~$0.18 per 80-chunk volume
- ~75% pass rate at 8.5/10 threshold
- Token usage tracked per operation

## Architecture

```
Input Text → Chunker → TextChunks → LLM Validation → ExtractedChunks
                                    ↓
                                   Claude API
                                    ↓
                              Score + Reasoning
                                    ↓
                              Threshold Filter (8.5/10)
                                    ↓
                              High-Quality Chunks
```

## Installation

### Prerequisites

```bash
# Install required packages
pip install anthropic

# Set API key
export ANTHROPIC_API_KEY="your-api-key-here"
```

### Verify Installation

```bash
python -c "from extraction.extractors.llm_extractor import LLMExtractor; print('✓ LLM Extractor available')"
```

## Usage

### Basic Usage

```python
from extraction.config import ExtractionConfig
from extraction.extractors.llm_extractor import LLMExtractor

# Create configuration with strict threshold
config = ExtractionConfig(llm_relevance_threshold=8.5)

# Initialize extractor
extractor = LLMExtractor(config)

# Extract and validate chunks
chunks = extractor.extract(text, "Marcus Aurelius")

# Use validated chunks
for chunk in chunks:
    print(f"Score: {chunk.score:.1f}/10")
    print(f"Reason: {chunk.relevance_reason}")
    print(f"Text: {chunk.text[:100]}...")
```

### Convenience Function

```python
from extraction.extractors import validate_with_llm

# Quick validation without creating config
chunks = validate_with_llm(
    text="Your text here...",
    query="Marcus Aurelius",
    threshold=8.5
)
```

### Advanced Usage

```python
# Custom configuration
config = ExtractionConfig(
    llm_relevance_threshold=9.0,      # Even stricter
    llm_temperature=0.1,               # More deterministic
    llm_model_name='claude-3-5-sonnet-20241022',
    chunk_size=512,
    chunk_overlap=50
)

extractor = LLMExtractor(config)

# Validate with statistics
chunks = extractor.extract(text, "Marcus Aurelius")

# Get detailed statistics
stats = extractor.get_statistics()
print(f"Pass rate: {stats['pass_rate']:.1f}%")
print(f"Average score: {stats['avg_score']:.2f}/10")
print(f"Tokens used: {stats['total_tokens_used']:,}")

# Get token usage details
from extraction.utils.token_tracker import get_tracker
tracker = get_tracker()
tracker.print_report()
```

## Configuration

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `llm_model_name` | `claude-3-5-sonnet-20241022` | Claude model to use |
| `llm_relevance_threshold` | `8.5` | Minimum score required (0-10) |
| `llm_temperature` | `0.2` | Temperature for consistency |
| `llm_max_tokens` | `1000` | Max tokens in response |
| `chunk_size` | `512` | Tokens per chunk |
| `chunk_overlap` | `50` | Overlap between chunks |

### Threshold Guidelines

- **0-3**: Not relevant or tangentially related
- **4-6**: Some relevance but not substantive
- **7-8**: Relevant but not exceptional
- **8.5-9**: Highly relevant and valuable ✓ (PASS)
- **9.5-10**: Exceptional, must-have content ✓ (PASS)

## Performance

### Expected Metrics

| Metric | Value |
|--------|-------|
| **Processing Speed** | 2-3 seconds per chunk |
| **Pass Rate** | ~75% at 8.5/10 threshold |
| **Token Usage** | ~500 tokens per chunk |
| **Cost per Volume** | ~$0.18 (80 chunks) |
| **Cost per 10 Volumes** | ~$1.80 |

### Example Run

```
Input: 80 chunks from semantic extractor
↓
LLM Validation (3-5 minutes)
↓
Output: 60 high-quality chunks (75% pass rate)
Cost: $0.18
```

## Validation Process

### 1. Chunk Preparation

```python
# Text is automatically chunked using TextChunker
# Chunks respect sentence boundaries
# Overlap preserves context
```

### 2. Claude Validation

For each chunk, Claude evaluates:
- ✓ Direct mentions of Marcus Aurelius
- ✓ Discussion of his philosophy, reign, or character
- ✓ Substantive content (not just name dropping)
- ✓ Overall value for understanding Marcus

### 3. Scoring

Claude returns:
```json
{
  "score": 8.7,
  "reason": "Discusses Marcus's Stoic philosophy in depth, including specific principles from Meditations. Highly valuable for understanding his worldview."
}
```

### 4. Filtering

- Score >= 8.5 → **PASS** → ExtractedChunk created
- Score < 8.5 → **FAIL** → Chunk rejected

## Statistics & Monitoring

### Extraction Statistics

```python
stats = extractor.get_statistics()

# Available metrics:
stats['total_chunks_evaluated']  # Total processed
stats['chunks_passed']            # Passed threshold
stats['chunks_failed']            # Below threshold
stats['pass_rate']                # Percentage passed
stats['avg_score']                # Average score
stats['score_distribution']       # List of all scores
stats['total_tokens_used']        # Total tokens
stats['api_errors']               # API errors encountered
stats['retries']                  # Retry attempts
```

### Token Usage Tracking

```python
from extraction.utils.token_tracker import get_tracker

tracker = get_tracker()
tracker.print_report()

# Output:
# ====================================================================
#                     TOKEN USAGE REPORT
# ====================================================================
# Session start: 2025-10-29T10:30:00
# Total operations: 80
#
# Token Usage:
#   Input tokens:  40,000
#   Output tokens: 4,000
#   Total tokens:  44,000
#
# Cost:
#   Total: $0.1800
#   Avg per operation: $0.002250
# ====================================================================
```

## Error Handling

### Automatic Retries

The extractor automatically handles:
- **Rate Limits**: Exponential backoff (5s, 10s, 15s)
- **API Errors**: 3 retry attempts with 2s delay
- **Connection Errors**: Automatic reconnection
- **Parse Errors**: Graceful fallback

### Example Error Handling

```python
try:
    chunks = extractor.extract(text, "Marcus Aurelius")
except ValueError as e:
    print(f"Invalid input: {e}")
except Exception as e:
    print(f"Extraction failed: {e}")
    # Check stats for details
    stats = extractor.get_statistics()
    print(f"API errors: {stats['api_errors']}")
    print(f"Retries: {stats['retries']}")
```

## Integration

### Pipeline Integration

```python
from extraction.extractors import (
    SemanticExtractor,
    LLMExtractor
)

# Step 1: Semantic extraction (fast, broad)
semantic = SemanticExtractor(config)
candidates = semantic.extract(text, "Marcus Aurelius")
# Result: ~80 chunks (semantic similarity >= 0.75)

# Step 2: LLM validation (slow, precise)
llm = LLMExtractor(config)
validated = llm.extract(text, "Marcus Aurelius")
# Result: ~60 chunks (LLM score >= 8.5)

# Final output: High-quality, validated chunks
```

### With NER Enhancement

```python
from extraction.extractors import (
    NERExtractor,
    SemanticExtractor,
    LLMExtractor
)

# Optional: Pre-filter with NER
ner = NERExtractor(config)
entity_chunks = ner.extract(text, "Marcus Aurelius")

# Semantic extraction
semantic = SemanticExtractor(config)
semantic_chunks = semantic.extract(text, "Marcus Aurelius")

# Final LLM validation
llm = LLMExtractor(config)
final_chunks = llm.extract(text, "Marcus Aurelius")
```

## Examples

### Example 1: High-Quality Content (PASS)

**Input:**
> Marcus Aurelius (121-180 CE) was Roman Emperor from 161 to 180 and is considered one of the most important Stoic philosophers. His personal writings, now known as Meditations, offer profound insights into Stoic philosophy...

**Output:**
```
Score: 9.2/10
Reason: Exceptional biographical and philosophical content about Marcus Aurelius. Discusses his role as emperor, his Stoic philosophy, and the significance of his Meditations. Highly valuable for understanding Marcus.
Status: ✓ PASS
```

### Example 2: Marginal Content (FAIL)

**Input:**
> The Roman Empire reached its greatest extent under Trajan. Later emperors included Marcus Aurelius and Commodus. The empire faced various challenges...

**Output:**
```
Score: 6.5/10
Reason: Mentions Marcus Aurelius but only in passing. No substantive discussion of his philosophy, reign, or character. Too brief and generic to be valuable.
Status: ✗ FAIL (below 8.5 threshold)
```

### Example 3: Irrelevant Content (FAIL)

**Input:**
> The Mediterranean climate during the second century was generally favorable for agriculture. Rome imported grain from Egypt...

**Output:**
```
Score: 1.0/10
Reason: No mention or relevance to Marcus Aurelius. Discusses climate and agriculture with no connection to the query.
Status: ✗ FAIL
```

## Running the Demo

```bash
# Set API key
export ANTHROPIC_API_KEY="your-key-here"

# Run the demo
python examples/demo_llm_extractor.py

# Expected output:
# - 5 test samples validated
# - Score distribution shown
# - Token usage tracked
# - Cost estimates provided
```

## Cost Analysis

### Pricing (as of October 2024)

**Claude 3.5 Sonnet:**
- Input: $3.00 per 1M tokens
- Output: $15.00 per 1M tokens

### Cost Breakdown

| Operation | Input Tokens | Output Tokens | Cost |
|-----------|-------------|---------------|------|
| 1 chunk validation | ~500 | ~50 | $0.00225 |
| 80 chunks (1 volume) | ~40,000 | ~4,000 | $0.18 |
| 10 volumes | ~400,000 | ~40,000 | $1.80 |
| 100 volumes | ~4M | ~400K | $18.00 |

### Cost Optimization Tips

1. **Adjust threshold**: Higher threshold (9.0) → fewer API calls needed
2. **Pre-filter**: Use semantic/NER extractors first to reduce LLM calls
3. **Batch processing**: Process multiple volumes in one session
4. **Cache results**: Save validated chunks to avoid re-processing

## Troubleshooting

### Issue: API Key Error

```
ValueError: Anthropic API key not configured
```

**Solution:**
```bash
export ANTHROPIC_API_KEY="your-key-here"
# Or add to .env file
```

### Issue: Rate Limits

```
RateLimitError: Rate limit exceeded
```

**Solution:**
- Automatic retry with exponential backoff
- Reduce batch size if processing many chunks
- Consider upgrading API tier

### Issue: Low Pass Rate

```
Only 10% of chunks passing validation
```

**Solution:**
- Lower threshold (e.g., 8.0 instead of 8.5)
- Check input quality (pre-filter with semantic extractor)
- Review validation prompt for your use case

### Issue: High Costs

```
Costs higher than expected
```

**Solution:**
- Enable pre-filtering (semantic + NER)
- Increase semantic threshold to reduce LLM calls
- Review chunk sizes (smaller chunks = more API calls)

## Best Practices

### 1. Pre-Filter First

```python
# Use semantic extractor to reduce LLM calls
semantic = SemanticExtractor(config)
candidates = semantic.extract(text, query)
# Then validate top candidates with LLM
```

### 2. Monitor Token Usage

```python
from extraction.utils.token_tracker import get_tracker

# Check costs periodically
tracker = get_tracker()
stats = tracker.get_statistics()
if stats['total_cost_usd'] > budget_limit:
    print("Warning: Approaching budget limit")
```

### 3. Tune Threshold

```python
# Start strict, relax if needed
thresholds = [9.5, 9.0, 8.5, 8.0]
for threshold in thresholds:
    config.llm_relevance_threshold = threshold
    chunks = extractor.extract(text, query)
    if len(chunks) >= desired_count:
        break
```

### 4. Log Everything

```python
import logging
logging.basicConfig(level=logging.INFO)

# Detailed logs for debugging
extractor = LLMExtractor(config)
chunks = extractor.extract(text, query)

# Review logs for issues
stats = extractor.get_statistics()
```

## API Reference

### LLMExtractor

```python
class LLMExtractor(BaseExtractor):
    """LLM-based extractor using Claude for validation."""
    
    def __init__(self, config: ExtractionConfig):
        """Initialize with configuration."""
        
    def extract(self, text: str, query: str) -> List[ExtractedChunk]:
        """Extract and validate chunks."""
        
    def validate_chunks(
        self,
        chunks: List[TextChunk],
        query: str
    ) -> List[ExtractedChunk]:
        """Validate chunks with Claude."""
        
    def get_statistics(self) -> Dict[str, Any]:
        """Get extraction statistics."""
        
    def reset_statistics(self) -> None:
        """Reset statistics counters."""
```

### validate_with_llm

```python
def validate_with_llm(
    text: str,
    query: str = "Marcus Aurelius",
    threshold: float = 8.5
) -> List[ExtractedChunk]:
    """Convenience function for quick validation."""
```

## Contributing

See the main [IMPLEMENTATION_GUIDE.md](../../IMPLEMENTATION_GUIDE.md) for contribution guidelines.

## License

See [LICENSE](../../LICENSE) for details.

## Support

For issues, questions, or feedback:
1. Check the [troubleshooting section](#troubleshooting)
2. Review the [demo script](../../examples/demo_llm_extractor.py)
3. Check token tracker logs for cost issues
4. Review Claude API documentation

---

**Author:** Marcus AI Team  
**Version:** 1.0.0  
**Last Updated:** October 2024  
**Status:** ✅ Production Ready





