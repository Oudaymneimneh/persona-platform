# LLM Extractor - Quick Start Guide

**5-Minute Setup for High-Precision Validation**

## Installation

```bash
# 1. Install dependencies
pip install anthropic

# 2. Set API key
export ANTHROPIC_API_KEY="your-key-here"
```

## Basic Usage

```python
from extraction.extractors import LLMExtractor
from extraction.config import ExtractionConfig

# Create config (8.5/10 threshold)
config = ExtractionConfig(llm_relevance_threshold=8.5)

# Initialize extractor
extractor = LLMExtractor(config)

# Validate chunks
chunks = extractor.extract(text, "Marcus Aurelius")

# Results
for chunk in chunks:
    print(f"{chunk.score:.1f}/10: {chunk.text[:80]}...")
```

## Even Simpler

```python
from extraction.extractors import validate_with_llm

# One-liner validation
chunks = validate_with_llm(text, threshold=8.5)
```

## With Statistics

```python
chunks = extractor.extract(text, "Marcus Aurelius")

stats = extractor.get_statistics()
print(f"Pass rate: {stats['pass_rate']:.1f}%")
print(f"Average score: {stats['avg_score']:.2f}/10")
print(f"Cost: ${stats['total_tokens_used'] * 0.000003:.4f}")
```

## Run Demo

```bash
export ANTHROPIC_API_KEY="your-key-here"
python examples/demo_llm_extractor.py
```

## Key Parameters

| Parameter | Default | What it does |
|-----------|---------|--------------|
| `llm_relevance_threshold` | 8.5 | Minimum score to pass (0-10) |
| `llm_temperature` | 0.2 | Lower = more consistent |
| `llm_model_name` | claude-3-5-sonnet-20241022 | Which Claude model |

## Expected Results

- **Input:** 80 chunks from semantic extractor
- **Output:** ~60 chunks passing 8.5/10 threshold (75%)
- **Time:** 3-5 minutes for 80 chunks
- **Cost:** ~$0.18 per 80 chunks

## Scoring Guide

- **8.5-9.0**: Highly relevant Marcus content ✓
- **9.0-10.0**: Exceptional, must-have content ✓
- **< 8.5**: Not substantive enough ✗

## Full Pipeline

```python
from extraction.extractors import (
    SemanticExtractor,
    LLMExtractor
)

# Step 1: Semantic (fast, broad)
semantic = SemanticExtractor(config)
candidates = semantic.extract(text, "Marcus Aurelius")
# → ~80 chunks

# Step 2: LLM (slow, precise)
llm = LLMExtractor(config)
final = llm.validate_chunks(candidates, "Marcus Aurelius")
# → ~60 chunks

print(f"Final: {len(final)} high-quality chunks")
```

## Troubleshooting

**API Key Error?**
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

**Rate Limits?**
- Automatic retry with backoff (built-in)
- Or reduce batch size

**Low Pass Rate?**
- Lower threshold: `llm_relevance_threshold=8.0`
- Or improve input quality (use semantic pre-filter)

## Documentation

- **Full Docs:** `extraction/extractors/LLM_EXTRACTOR_README.md`
- **Demo:** `examples/demo_llm_extractor.py`
- **Tests:** `extraction/extractors/test_llm_extractor.py`

## Quick Commands

```bash
# Verify installation
python extraction/extractors/test_llm_extractor.py

# Run demo
python examples/demo_llm_extractor.py

# Check costs
python -c "from extraction.utils.token_tracker import get_tracker; get_tracker().print_report()"
```

---

**That's it!** You're ready to use high-precision LLM validation. 🚀





