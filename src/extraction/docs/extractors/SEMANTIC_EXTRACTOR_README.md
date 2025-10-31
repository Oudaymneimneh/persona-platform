# Semantic Extractor

## Overview

The **SemanticExtractor** is a high-precision extraction component that uses state-of-the-art sentence transformers to identify semantically relevant passages about Marcus Aurelius. It applies a strict similarity threshold (0.75) to ensure only the most relevant content is extracted.

## Features

### Core Capabilities
- **Semantic Similarity**: Uses `all-mpnet-base-v2` model for 768-dimensional embeddings
- **High Precision**: 0.75 cosine similarity threshold filters out marginally relevant content
- **Batch Processing**: Efficiently processes multiple chunks in parallel
- **Query Expansion**: Automatically expands queries with related terms for better recall
- **Integration Ready**: Works seamlessly with NER-filtered chunks in the pipeline
- **Comprehensive Logging**: Detailed statistics and similarity distributions

### Technical Specifications

| Property | Value |
|----------|-------|
| Model | `all-mpnet-base-v2` |
| Embedding Dimensions | 768 |
| Max Sequence Length | 384 tokens |
| Default Threshold | 0.75 (high precision) |
| Processing Speed | ~5-10 chunks/second (CPU) |
| Model Size | 420MB |
| Cost | $0.00 (runs locally!) |

### Expected Performance

With high precision settings (threshold 0.75):

```
Input:  200 chunks (from NER filtering)
Output:  ~80 chunks (40% pass rate)
Precision: Very High (minimal false positives)
Recall: Moderate (may miss some edge cases)
```

## Installation

### Requirements

```bash
pip install sentence-transformers>=2.0.0
pip install scikit-learn>=1.0.0
pip install numpy>=1.20.0
```

### Model Download

The model downloads automatically on first use (requires internet connection):

```python
from extraction.extractors import SemanticExtractor
from extraction.config import ExtractionConfig

config = ExtractionConfig()
extractor = SemanticExtractor(config)  # Downloads model on first run
```

## Usage

### Basic Usage

```python
from extraction.extractors import SemanticExtractor, semantic_search
from extraction.config import ExtractionConfig

# Method 1: Using configuration
config = ExtractionConfig(semantic_similarity_threshold=0.75)
extractor = SemanticExtractor(config)

# Extract from raw text
chunks = extractor.extract(
    text="Marcus Aurelius was a Roman emperor and Stoic philosopher...",
    query="Marcus Aurelius philosophy"
)

# Method 2: Using convenience function
chunks = semantic_search(
    text="Long text here...",
    query="Marcus Aurelius Stoicism",
    threshold=0.75
)

# Process results
for chunk in chunks:
    print(f"Score: {chunk.score:.3f}")
    print(f"Text: {chunk.text[:100]}...")
    print(f"Reason: {chunk.relevance_reason}")
    print()
```

### Advanced Usage

#### Process Pre-Chunked Text

```python
from extraction.processors.chunker import TextChunker

# Chunk text first
chunker = TextChunker(config)
text_chunks = chunker.chunk_text(long_text, source="document.txt")

# Search for similar chunks
results = extractor.search_similar_chunks(text_chunks, query="Marcus Aurelius")

print(f"Found {len(results)} relevant chunks out of {len(text_chunks)}")
```

#### Integration with NER Pipeline

```python
from extraction.extractors import NERExtractor, SemanticExtractor

# Step 1: NER filtering
ner_extractor = NERExtractor(config)
ner_chunks = ner_extractor.extract(text, query="Marcus Aurelius")

# Step 2: Semantic filtering (high precision)
semantic_extractor = SemanticExtractor(config)
# Convert NER chunks to TextChunks and search
final_chunks = semantic_extractor.search_similar_chunks(
    convert_to_text_chunks(ner_chunks),
    query="Marcus Aurelius philosophy Stoicism"
)

print(f"Pipeline: {len(text)} chars → {len(ner_chunks)} NER → {len(final_chunks)} semantic")
```

#### Enable Embedding Cache

```python
# Enable cache for repeated queries (uses more memory)
extractor.enable_cache(True)

# Run multiple queries
for query in queries:
    chunks = extractor.extract(text, query)
    # Process chunks...

# Disable and clear cache
extractor.enable_cache(False)
```

#### Get Statistics

```python
stats = extractor.get_statistics()

print(f"Embeddings computed: {stats['total_embeddings_computed']}")
print(f"Similarities computed: {stats['total_similarities_computed']}")
print(f"Model: {stats['model_info']['name']}")
print(f"Dimensions: {stats['model_info']['dimensions']}")
print(f"Threshold: {stats['threshold']}")
print(f"Mode: {stats['mode']}")
```

## Query Expansion

The extractor automatically expands queries with related terms to improve recall without hurting precision:

| Original Query | Expanded Query |
|----------------|----------------|
| "Marcus Aurelius" | "Marcus Aurelius philosophy Stoicism Meditations emperor philosopher" |
| "Stoic" | "Stoicism philosophy Marcus Aurelius virtue ethics" |
| "Meditations" | "Meditations Marcus Aurelius Stoic philosophy emperor writings" |
| "emperor" | "Marcus Aurelius Roman philosophy Stoic" |

This helps catch relevant passages that use related terminology without explicitly matching all query terms.

## Threshold Tuning

### Recommended Thresholds

| Threshold | Use Case | Pass Rate | Precision | Recall |
|-----------|----------|-----------|-----------|--------|
| 0.60-0.65 | High Recall | ~70% | Medium | High |
| 0.70 | Balanced | ~50% | Good | Good |
| **0.75** | **High Precision** (default) | ~40% | **Very High** | Moderate |
| 0.80-0.85 | Very High Precision | ~20% | Excellent | Low |

### How to Adjust

```python
# High recall mode (more results, some false positives)
config = ExtractionConfig(semantic_similarity_threshold=0.65)

# Balanced mode
config = ExtractionConfig(semantic_similarity_threshold=0.70)

# High precision mode (default - fewer results, minimal false positives)
config = ExtractionConfig(semantic_similarity_threshold=0.75)

# Very high precision mode (very selective)
config = ExtractionConfig(semantic_similarity_threshold=0.80)

extractor = SemanticExtractor(config)
```

## Performance Characteristics

### Speed Benchmarks

| Task | Time (CPU) | Time (GPU) |
|------|-----------|-----------|
| Model loading | ~2-3 seconds | ~1-2 seconds |
| Single embedding | ~15-30ms | ~5-10ms |
| Batch embedding (100 chunks) | ~1-2 seconds | ~0.3-0.5 seconds |
| Similarity calculation (100 chunks) | ~5-10ms | ~2-5ms |

### Memory Usage

- Model: ~420MB (constant)
- Per chunk embedding: ~3KB (768 floats × 4 bytes)
- 100 chunks: ~420MB + 300KB = ~420.3MB
- 1000 chunks: ~420MB + 3MB = ~423MB

### Scaling

The extractor scales linearly with the number of chunks:

```
100 chunks:   ~1-2 seconds
500 chunks:   ~5-10 seconds
1000 chunks:  ~10-20 seconds
5000 chunks:  ~50-100 seconds
```

## Output Format

Each extracted chunk includes:

```python
ExtractedChunk(
    text="Marcus Aurelius was a Roman emperor...",
    source="document.txt",
    start_pos=0,
    end_pos=150,
    score=0.823,  # Cosine similarity score (0.0-1.0)
    relevance_reason="Semantic similarity: 0.823 (threshold: 0.75)",
    metadata={
        'extractor': 'SemanticExtractor',
        'chunk_id': 5,
        'token_count': 128,
        'sentence_count': 3,
        'similarity_score': 0.823
    }
)
```

## Logging and Monitoring

### Enable Detailed Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# or for debugging
logging.basicConfig(level=logging.DEBUG)
```

### Key Log Messages

The extractor logs:
- Model loading and initialization
- Query expansion details
- Embedding computation progress
- Similarity score distributions
- Pass rates at different thresholds
- Processing statistics

### Similarity Distribution Analysis

The extractor automatically logs similarity distributions:

```
Similarity score distribution:
  Min:    0.234
  P10:    0.456
  P25:    0.567
  P50:    0.678  (median)
  P75:    0.745
  P90:    0.823
  P95:    0.867
  P99:    0.923
  Max:    0.956
  Mean:   0.654
  Std:    0.187

Pass rates at different thresholds:
  0.60:   145 chunks (72.5%)
  0.65:   132 chunks (66.0%)
  0.70:   108 chunks (54.0%)
  0.75:    82 chunks (41.0%) <- CURRENT
  0.80:    56 chunks (28.0%)
```

This helps you understand if the threshold is appropriate for your data.

## Integration with Pipeline

### Full Extraction Pipeline

```python
from extraction.config import ExtractionConfig
from extraction.extractors import NERExtractor, SemanticExtractor, LLMExtractor
from extraction.processors.chunker import TextChunker
from extraction.processors.context_builder import ContextBuilder
from extraction.utils.deduplicator import Deduplicator

# Initialize configuration
config = ExtractionConfig(
    semantic_similarity_threshold=0.75,
    llm_relevance_threshold=8.5,
    chunk_size=512,
    chunk_overlap=50
)

# Step 1: Chunk text
chunker = TextChunker(config)
chunks = chunker.chunk_text(long_text, source="gibbon_vol1.txt")
print(f"Step 1: {len(chunks)} chunks created")

# Step 2: NER filtering (broad recall)
ner_extractor = NERExtractor(config)
ner_chunks = ner_extractor.extract_from_chunks(chunks, query="Marcus Aurelius")
print(f"Step 2: {len(ner_chunks)} chunks after NER (mentions MA)")

# Step 3: Semantic filtering (high precision)
semantic_extractor = SemanticExtractor(config)
semantic_chunks = semantic_extractor.search_similar_chunks(
    convert_to_text_chunks(ner_chunks),
    query="Marcus Aurelius philosophy Stoicism"
)
print(f"Step 3: {len(semantic_chunks)} chunks after semantic (similar to query)")

# Step 4: LLM validation (highest precision)
llm_extractor = LLMExtractor(config)
final_chunks = llm_extractor.validate_chunks(semantic_chunks)
print(f"Step 4: {len(final_chunks)} chunks after LLM (highly relevant)")

# Step 5: Add context
context_builder = ContextBuilder(config)
contextualized = context_builder.add_context(final_chunks, original_text)
print(f"Step 5: {len(contextualized)} chunks with context")

# Step 6: Deduplicate
deduplicator = Deduplicator(config)
unique_chunks = deduplicator.deduplicate(contextualized)
print(f"Step 6: {len(unique_chunks)} unique chunks (final)")

# Pipeline summary
print(f"\nPipeline: {len(chunks)} → {len(ner_chunks)} → {len(semantic_chunks)} → {len(unique_chunks)}")
print(f"Reduction: {len(chunks)} → {len(unique_chunks)} ({len(unique_chunks)/len(chunks)*100:.1f}%)")
```

## Troubleshooting

### Issue: Model Download Fails

**Solution**: Ensure internet connection and try manual download:

```python
from sentence_transformers import SentenceTransformer

# Manual download
model = SentenceTransformer('all-mpnet-base-v2')
```

### Issue: Out of Memory

**Solution**: Reduce batch size or process in smaller batches:

```python
# Process chunks in smaller batches
batch_size = 50
for i in range(0, len(chunks), batch_size):
    batch = chunks[i:i+batch_size]
    results = extractor.search_similar_chunks(batch, query)
    # Process results...
```

### Issue: Low Pass Rate (< 20%)

**Possible causes**:
1. Threshold too high → Lower to 0.70 or 0.65
2. Query not specific enough → Use more descriptive queries
3. Text not actually relevant → Expected behavior!

### Issue: High Pass Rate (> 80%)

**Possible causes**:
1. Threshold too low → Increase to 0.75 or 0.80
2. Query too generic → Use more specific queries
3. Text already highly filtered → May be fine!

### Issue: Slow Performance

**Solutions**:
1. Use GPU if available: Model automatically uses CUDA if available
2. Enable batch processing (already default)
3. Reduce chunk count via NER pre-filtering
4. Consider using smaller model (trade-off accuracy)

## Testing

Run the component test:

```bash
cd /Users/build/marcus-ai-unified
PYTHONPATH=. python extraction/extractors/semantic_extractor.py
```

Run the demonstration:

```bash
PYTHONPATH=. python examples/demo_semantic_extractor.py
```

## Comparison with Other Extractors

| Feature | Semantic | NER | LLM |
|---------|----------|-----|-----|
| Precision | High | Medium | Very High |
| Recall | Good | High | Medium |
| Speed | Fast | Very Fast | Slow |
| Cost | Free | Free | Expensive |
| Context Understanding | Excellent | Limited | Excellent |
| Entity Detection | No | Yes | Yes |
| Reasoning | No | No | Yes |

**Best Practice**: Use all three in sequence:
1. NER for broad filtering (fast, free)
2. Semantic for relevance scoring (fast, free)
3. LLM for final validation (slow, expensive, but very accurate)

## Configuration Reference

All configuration options in `ExtractionConfig`:

```python
config = ExtractionConfig(
    # Semantic settings
    embedding_model_name='all-mpnet-base-v2',
    semantic_similarity_threshold=0.75,
    
    # Chunk settings
    chunk_size=512,
    chunk_overlap=50,
    
    # Quality control
    min_chunk_length=100,
    require_entity_match=True,
    deduplicate=True
)
```

## Credits

- **Model**: [all-mpnet-base-v2](https://huggingface.co/sentence-transformers/all-mpnet-base-v2) by Sentence Transformers
- **Library**: [sentence-transformers](https://www.sbert.net/) by UKP Lab
- **Implementation**: Marcus AI Team

## License

This extractor is part of the Marcus AI project. See main LICENSE file for details.

## Related Documentation

- [Base Extractor](./base_extractor.py) - Abstract base class
- [NER Extractor](./ner_extractor.py) - Named entity recognition
- [LLM Extractor](./llm_extractor.py) - LLM-based validation
- [Extraction Config](../config.py) - Configuration options
- [Text Chunker](../processors/chunker.py) - Text chunking

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the logs with `level=logging.DEBUG`
3. Test with the demo script
4. Check similarity distributions to tune threshold

---

**Status**: ✅ Production Ready  
**Version**: 1.0.0  
**Last Updated**: 2025-10-29





