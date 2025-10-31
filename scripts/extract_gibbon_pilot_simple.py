#!/usr/bin/env python3
"""
SIMPLIFIED pilot extraction - tests core pipeline without ML models.
Fast iteration for validation.

Pipeline: Chunk → NER Filter → Dedup → Review
(Skips semantic and LLM for speed)
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from extraction.extractors.ner_extractor import NERExtractor
from extraction.processors.chunker import TextChunker, TextChunk
from extraction.utils.deduplicator import remove_duplicates
from extraction.config import ExtractionConfig


def chunk_to_dict(chunk: TextChunk) -> Dict:
    """Convert TextChunk to dict."""
    return {
        'text': chunk.text,
        'start_pos': chunk.start_pos,
        'end_pos': chunk.end_pos,
        'chunk_id': chunk.chunk_id,
        'token_count': chunk.token_count,
        'sentence_count': chunk.sentence_count,
        'metadata': chunk.metadata
    }


def extracted_to_dict(chunk) -> Dict:
    """Convert ExtractedChunk to dict."""
    return {
        'text': chunk.text,
        'source': chunk.source,
        'start_pos': chunk.start_pos,
        'end_pos': chunk.end_pos,
        'score': chunk.score,
        'relevance_reason': chunk.relevance_reason,
        'metadata': chunk.metadata
    }


def main():
    print("\n" + "🔬 "*30)
    print("SIMPLIFIED PILOT EXTRACTION - NO ML MODELS")
    print("🔬 "*30 + "\n")
    
    # Setup
    input_file = Path("data/source/gibbon/marcus_chapters_pilot.txt")
    output_dir = Path("output/extracted/gibbon_pilot_v2")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if not input_file.exists():
        print(f"❌ Input file not found: {input_file}")
        print("   Run: python scripts/download_gibbon_pilot_v2.py")
        sys.exit(1)
    
    # Load text
    print(f"📖 Loading: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    word_count = len(text.split())
    print(f"   {word_count:,} words\n")
    
    stats = {"start_time": datetime.now().isoformat(), "stages": {}}
    
    # Stage 1: Chunking
    print("="*60)
    print("STAGE 1: Text Chunking")
    print("="*60)
    
    start = time.time()
    config = ExtractionConfig()
    chunker = TextChunker(config)
    chunk_objects = chunker.chunk_text(text, source="pilot")
    chunks = [chunk_to_dict(c) for c in chunk_objects]
    elapsed = time.time() - start
    
    stats["stages"]["1_chunking"] = {
        "input_words": word_count,
        "output_chunks": len(chunks),
        "elapsed_sec": round(elapsed, 2)
    }
    
    print(f"✓ Created {len(chunks)} chunks in {elapsed:.2f}s")
    if chunks:
        avg_size = sum(len(c['text'].split()) for c in chunks) / len(chunks)
        print(f"  Avg size: {avg_size:.0f} words/chunk\n")
    
    # Stage 2: NER Filtering
    print("="*60)
    print("STAGE 2: NER Filtering (Marcus Aurelius mentions)")
    print("="*60)
    
    start = time.time()
    ner = NERExtractor(config)
    query = "Marcus Aurelius"
    extracted_chunks = ner.extract(text, query)
    filtered = [extracted_to_dict(c) for c in extracted_chunks]
    elapsed = time.time() - start
    
    pass_rate = len(filtered) / len(chunks) * 100 if chunks else 0
    
    stats["stages"]["2_ner"] = {
        "input_chunks": len(chunks),
        "output_chunks": len(filtered),
        "pass_rate_pct": round(pass_rate, 1),
        "elapsed_sec": round(elapsed, 2)
    }
    
    print(f"✓ Filtered to {len(filtered)} chunks ({pass_rate:.1f}% pass)")
    print(f"  Processing time: {elapsed:.2f}s\n")
    
    # Stage 3: Deduplication
    print("="*60)
    print("STAGE 3: Deduplication")
    print("="*60)
    
    start = time.time()
    final_chunks = remove_duplicates(filtered)
    elapsed = time.time() - start
    
    removed = len(filtered) - len(final_chunks)
    
    stats["stages"]["3_dedup"] = {
        "input_chunks": len(filtered),
        "output_chunks": len(final_chunks),
        "removed_duplicates": removed,
        "elapsed_sec": round(elapsed, 2)
    }
    
    print(f"✓ Removed {removed} duplicates")
    print(f"  Final count: {len(final_chunks)} unique chunks\n")
    
    # Save outputs
    print("="*60)
    print("SAVING RESULTS")
    print("="*60)
    
    stats["end_time"] = datetime.now().isoformat()
    stats["final_chunk_count"] = len(final_chunks)
    
    # Main JSON
    output_file = output_dir / "chunks.json"
    with open(output_file, 'w') as f:
        json.dump(final_chunks, f, indent=2)
    print(f"💾 Chunks: {output_file}")
    
    # Stats
    stats_file = output_dir / "stats.json"
    with open(stats_file, 'w') as f:
        json.dump(stats, f, indent=2)
    print(f"💾 Stats: {stats_file}")
    
    # Human-readable samples
    sample_file = output_dir / "samples.txt"
    with open(sample_file, 'w') as f:
        f.write("PILOT EXTRACTION - SAMPLE CHUNKS\n")
        f.write("="*80 + "\n\n")
        
        for i, chunk in enumerate(final_chunks[:5], 1):
            f.write(f"SAMPLE {i}/{min(5, len(final_chunks))}\n")
            f.write("-"*80 + "\n")
            f.write(f"{chunk['text']}\n\n")
            f.write(f"Score: {chunk.get('score', 'N/A')}\n")
            f.write(f"Reason: {chunk.get('relevance_reason', 'N/A')}\n")
            f.write(f"Words: {len(chunk['text'].split())}\n")
            f.write("\n" + "="*80 + "\n\n")
    
    print(f"💾 Samples: {sample_file}\n")
    
    # Summary
    print("="*60)
    print("📊 SUMMARY")
    print("="*60)
    print(f"Pipeline: {word_count:,} words → {len(chunks)} chunks → {len(filtered)} NER → {len(final_chunks)} final")
    print(f"\nFinal output: {len(final_chunks)} Marcus Aurelius passages ready for review")
    print(f"\n✅ Pilot complete! Review samples at:")
    print(f"   {sample_file}")


if __name__ == "__main__":
    main()

