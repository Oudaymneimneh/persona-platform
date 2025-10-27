# ETL Pipeline for Marcus Aurelius Cognitive AI

## Overview

This is a production-grade ETL (Extract, Transform, Load) pipeline for processing Stoic philosophical texts into a RAG-ready knowledge base.

## Legal & Ethical Notice

**All sources used are PUBLIC DOMAIN:**
- Marcus Aurelius' Meditations (~170 AD) - Public domain
- Seneca's works (~65 AD) - Public domain  
- Epictetus' works (~125 AD) - Public domain
- Project Gutenberg only hosts public domain works

**Compliance:**
- ✅ Legal to download and process
- ✅ Legal to redistribute
- ✅ No copyright violations
- ✅ Respects robots.txt
- ✅ Rate-limited API calls

## Tools Selected (Best-in-Class)

### Why These Tools?

**Selection criteria:**
1. Industry standard
2. Active maintenance
3. Robust error handling
4. Production-ready
5. Well-documented

**Tools chosen:**

| Task | Tool | Why |
|------|------|-----|
| HTTP | `requests` | Industry standard, reliable |
| PDF | `pdfplumber` | Better table/layout handling than PyPDF2 |
| EPUB | `ebooklib` | Standard for EPUB processing |
| Text cleaning | `ftfy` + `unidecode` | Fixes encoding issues perfectly |
| NLP | `spaCy` | Production-ready, fast, accurate |
| Keywords | `scikit-learn` | TF-IDF implementation |
| Embeddings | `sentence-transformers` | State-of-the-art semantic similarity |
| Dedup | `datasketch` | MinHash LSH for scale |

## Architecture

```
tools/etl_pipeline/
├── 1_collector.py       # Download from public sources
├── 2_extractor.py       # Extract text from various formats
├── 3_cleaner.py         # Clean and normalize text
├── 4_structurer.py      # Detect book/passage structure
├── 5_metadata.py        # Extract themes, keywords, entities
├── 6_deduplicator.py    # Remove duplicates
└── pipeline.py          # Orchestrate all steps
```

## Mental Models Applied

### 1. First Principles Thinking
- What's the core problem? Get clean, structured text for RAG
- What's essential? Quality over quantity
- What can be automated? Everything except validation

### 2. Inversion
- What could go wrong? Bad encoding, duplicate content, wrong structure
- How to prevent? Validation at each step, idempotent operations

### 3. Second-Order Thinking
- Immediate: Get more data
- Second-order: Need deduplication, need quality metrics
- Third-order: Need monitoring, need versioning

### 4. Margin of Safety
- Over-engineer cleaning (multiple methods)
- Validate at each step
- Keep raw data separate from processed

### 5. Systems Thinking
- Each step depends on previous quality
- Feedback loops for improvement
- Metrics at each stage

## Usage

```bash
# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Run full pipeline
python pipeline.py --source meditations --output data/processed/

# Or run individual steps
python 1_collector.py
python 2_extractor.py
# etc.
```

## Quality Metrics

Each step tracks:
- Success rate
- Processing time
- Data quality scores
- Error rates

## Data Provenance

Every chunk tracks:
- Original source
- Processing steps applied
- Timestamps
- Version info

