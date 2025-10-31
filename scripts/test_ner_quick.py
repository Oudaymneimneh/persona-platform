#!/usr/bin/env python3
"""Quick test of NER extractor on small sample."""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from extraction.extractors.ner_extractor import NERExtractor
from extraction.config import ExtractionConfig

# Load small sample
input_file = Path("data/source/gibbon/marcus_small_pilot.txt")
print(f"Loading: {input_file}")

with open(input_file, 'r', encoding='utf-8') as f:
    text = f.read()

word_count = len(text.split())
print(f"Words: {word_count:,}")

# Test NER
print("\nRunning NER extraction...")
config = ExtractionConfig()
ner = NERExtractor(config)

try:
    extracted = ner.extract(text, "Marcus Aurelius")
    print(f"✓ Extracted {len(extracted)} chunks")
    
    for i, chunk in enumerate(extracted[:3], 1):
        print(f"\nChunk {i}:")
        print(f"  Text: {chunk.text[:100]}...")
        print(f"  Score: {chunk.score}")
        print(f"  Reason: {chunk.relevance_reason}")
        
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()





