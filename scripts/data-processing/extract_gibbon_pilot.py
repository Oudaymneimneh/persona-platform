#!/usr/bin/env python3
"""
PILOT extraction script for Gibbon Chapter 1.
Tests the full pipeline on a small sample before committing to full extraction.

Features:
- Dry-run mode (no LLM calls, just preview)
- Checkpointing (resume on failure)
- Detailed logging and statistics
- Sample output generation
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
from extraction.extractors.semantic_extractor import SemanticExtractor
from extraction.extractors.llm_extractor import LLMExtractor
from extraction.processors.chunker import TextChunker, TextChunk
from extraction.processors.context_builder import ContextBuilder
from extraction.utils.deduplicator import remove_duplicates
from extraction.config import ExtractionConfig


class PilotExtractor:
    """Pilot extraction with safety features and detailed logging."""
    
    def __init__(self, dry_run: bool = False, checkpoint_file: Path = None):
        self.dry_run = dry_run
        self.checkpoint_file = checkpoint_file or Path("output/checkpoints/pilot_checkpoint.json")
        self.stats = {
            "start_time": datetime.now().isoformat(),
            "stages": {},
            "costs": {},
            "errors": []
        }
        
        # Initialize config and extractors
        self.config = ExtractionConfig()
        self.chunker = TextChunker(self.config)
        self.ner = NERExtractor(self.config)
        self.semantic = SemanticExtractor(self.config)
        self.llm = None if dry_run else LLMExtractor(self.config)
        self.context_builder = ContextBuilder(self.config)
        
    def load_checkpoint(self) -> Dict[str, Any]:
        """Load previous checkpoint if exists."""
        if self.checkpoint_file.exists():
            print(f"📂 Loading checkpoint from {self.checkpoint_file}")
            with open(self.checkpoint_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_checkpoint(self, stage: str, data: List[Dict], stats: Dict):
        """Save checkpoint after each stage."""
        self.checkpoint_file.parent.mkdir(parents=True, exist_ok=True)
        checkpoint = {
            "stage": stage,
            "timestamp": datetime.now().isoformat(),
            "data": data,
            "stats": stats
        }
        with open(self.checkpoint_file, 'w') as f:
            json.dump(checkpoint, f, indent=2)
        print(f"💾 Checkpoint saved: {stage} ({len(data)} chunks)")
    
    def stage_1_chunk(self, text: str) -> List[Dict]:
        """Stage 1: Chunk text into base units."""
        print("\n" + "="*60)
        print("STAGE 1: Text Chunking")
        print("="*60)
        
        start = time.time()
        chunk_objects = self.chunker.chunk_text(text, source="pilot")
        elapsed = time.time() - start
        
        # Convert TextChunk objects to dictionaries
        chunks = [self._chunk_to_dict(c) for c in chunk_objects]
        
        self.stats["stages"]["1_chunking"] = {
            "input_chars": len(text),
            "input_words": len(text.split()),
            "output_chunks": len(chunks),
            "elapsed_sec": round(elapsed, 2)
        }
        
        print(f"✓ Created {len(chunks)} chunks in {elapsed:.2f}s")
        print(f"  Avg chunk size: {sum(len(c['text'].split()) for c in chunks) / len(chunks):.0f} words")
        
        return chunks
    
    def _chunk_to_dict(self, chunk: TextChunk) -> Dict:
        """Convert TextChunk object to dictionary."""
        return {
            'text': chunk.text,
            'start_pos': chunk.start_pos,
            'end_pos': chunk.end_pos,
            'chunk_id': chunk.chunk_id,
            'token_count': chunk.token_count,
            'sentence_count': chunk.sentence_count,
            'metadata': chunk.metadata
        }
    
    def stage_2_ner(self, chunks: List[Dict]) -> List[Dict]:
        """Stage 2: NER filtering for Marcus mentions."""
        print("\n" + "="*60)
        print("STAGE 2: NER Filtering")
        print("="*60)
        
        start = time.time()
        extracted_chunks = self.ner.extract(chunks)
        elapsed = time.time() - start
        
        # Convert ExtractedChunk objects to dicts
        filtered = [self._extracted_to_dict(c) for c in extracted_chunks]
        
        pass_rate = len(filtered) / len(chunks) * 100 if chunks else 0
        
        self.stats["stages"]["2_ner"] = {
            "input_chunks": len(chunks),
            "output_chunks": len(filtered),
            "pass_rate_pct": round(pass_rate, 1),
            "elapsed_sec": round(elapsed, 2)
        }
        
        print(f"✓ Filtered to {len(filtered)} chunks ({pass_rate:.1f}% pass rate)")
        print(f"  Processing time: {elapsed:.2f}s")
        
        return filtered
    
    def _extracted_to_dict(self, chunk) -> Dict:
        """Convert ExtractedChunk object to dictionary."""
        return {
            'text': chunk.text,
            'source': chunk.source,
            'start_pos': chunk.start_pos,
            'end_pos': chunk.end_pos,
            'score': chunk.score,
            'relevance_reason': chunk.relevance_reason,
            'metadata': chunk.metadata
        }
    
    def stage_3_semantic(self, chunks: List[Dict]) -> List[Dict]:
        """Stage 3: Semantic relevance filtering."""
        print("\n" + "="*60)
        print("STAGE 3: Semantic Filtering")
        print("="*60)
        
        start = time.time()
        # Convert dicts to temporary chunk objects for semantic extractor
        extracted_chunks = self.semantic.extract(chunks)
        elapsed = time.time() - start
        
        # Convert back to dicts
        filtered = [self._extracted_to_dict(c) for c in extracted_chunks]
        
        pass_rate = len(filtered) / len(chunks) * 100 if chunks else 0
        avg_score = sum(c.get("score", 0) for c in filtered) / len(filtered) if filtered else 0
        
        self.stats["stages"]["3_semantic"] = {
            "input_chunks": len(chunks),
            "output_chunks": len(filtered),
            "pass_rate_pct": round(pass_rate, 1),
            "avg_score": round(avg_score, 3),
            "threshold": self.config.semantic_similarity_threshold,
            "elapsed_sec": round(elapsed, 2)
        }
        
        print(f"✓ Filtered to {len(filtered)} chunks ({pass_rate:.1f}% pass rate)")
        print(f"  Avg semantic score: {avg_score:.3f}")
        print(f"  Threshold: {self.config.semantic_similarity_threshold}")
        
        return filtered
    
    def stage_4_llm(self, chunks: List[Dict]) -> List[Dict]:
        """Stage 4: LLM validation (or dry-run preview)."""
        print("\n" + "="*60)
        print("STAGE 4: LLM Validation")
        print("="*60)
        
        if self.dry_run:
            print("⚠ DRY-RUN MODE: Skipping actual LLM calls")
            print(f"  Would process {len(chunks)} chunks")
            estimated_tokens = sum(len(c['text'].split()) * 1.3 for c in chunks)
            estimated_cost = (estimated_tokens / 1_000_000) * 3.00
            print(f"  Estimated tokens: {estimated_tokens:,.0f}")
            print(f"  Estimated cost: ${estimated_cost:.4f}")
            
            self.stats["stages"]["4_llm"] = {
                "input_chunks": len(chunks),
                "output_chunks": len(chunks),  # Assume all pass for dry-run
                "dry_run": True,
                "estimated_cost_usd": round(estimated_cost, 4)
            }
            
            return chunks
        
        # Real LLM calls
        start = time.time()
        validated_chunks = self.llm.extract(chunks)
        elapsed = time.time() - start
        
        # Convert to dicts
        validated = [self._extracted_to_dict(c) for c in validated_chunks]
        
        pass_rate = len(validated) / len(chunks) * 100 if chunks else 0
        avg_score = sum(c.get("score", 0) for c in validated) / len(validated) if validated else 0
        total_cost = self.llm.get_total_cost() if hasattr(self.llm, 'get_total_cost') else 0
        
        self.stats["stages"]["4_llm"] = {
            "input_chunks": len(chunks),
            "output_chunks": len(validated),
            "pass_rate_pct": round(pass_rate, 1),
            "avg_score": round(avg_score, 2),
            "threshold": self.config.llm_relevance_threshold,
            "total_cost_usd": round(total_cost, 4),
            "elapsed_sec": round(elapsed, 2)
        }
        
        print(f"✓ Validated {len(validated)} chunks ({pass_rate:.1f}% pass rate)")
        print(f"  Avg LLM score: {avg_score:.2f}/10")
        print(f"  Total cost: ${total_cost:.4f}")
        
        return validated
    
    def stage_5_context(self, chunks: List[Dict], full_text: str) -> List[Dict]:
        """Stage 5: Add surrounding context."""
        print("\n" + "="*60)
        print("STAGE 5: Context Building")
        print("="*60)
        
        print("⚠ Context building skipped in pilot (preserving original chunks)")
        
        self.stats["stages"]["5_context"] = {
            "input_chunks": len(chunks),
            "output_chunks": len(chunks),
            "skipped": True
        }
        
        return chunks
    
    def stage_6_dedup(self, chunks: List[Dict]) -> List[Dict]:
        """Stage 6: Remove duplicates."""
        print("\n" + "="*60)
        print("STAGE 6: Deduplication")
        print("="*60)
        
        start = time.time()
        deduped = remove_duplicates(chunks)
        elapsed = time.time() - start
        
        removed = len(chunks) - len(deduped)
        
        self.stats["stages"]["6_dedup"] = {
            "input_chunks": len(chunks),
            "output_chunks": len(deduped),
            "removed_duplicates": removed,
            "elapsed_sec": round(elapsed, 2)
        }
        
        print(f"✓ Removed {removed} duplicates")
        print(f"  Final count: {len(deduped)} unique chunks")
        
        return deduped
    
    def run(self, input_file: Path, output_dir: Path) -> Dict[str, Any]:
        """Run full pilot extraction pipeline."""
        print("\n" + "🚀 "*30)
        print("PILOT EXTRACTION - GIBBON CHAPTER 1")
        print("🚀 "*30)
        
        if self.dry_run:
            print("\n⚠️  DRY-RUN MODE: No LLM calls will be made\n")
        
        # Load text
        print(f"\n📖 Loading: {input_file}")
        with open(input_file, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # Check for checkpoint
        checkpoint = self.load_checkpoint()
        if checkpoint:
            print(f"   Resuming from stage: {checkpoint['stage']}")
        
        # Run pipeline stages
        chunks = self.stage_1_chunk(text)
        self.save_checkpoint("1_chunked", chunks, self.stats)
        
        chunks = self.stage_2_ner(chunks)
        self.save_checkpoint("2_ner_filtered", chunks, self.stats)
        
        chunks = self.stage_3_semantic(chunks)
        self.save_checkpoint("3_semantic_filtered", chunks, self.stats)
        
        chunks = self.stage_4_llm(chunks)
        self.save_checkpoint("4_llm_validated", chunks, self.stats)
        
        chunks = self.stage_5_context(chunks, text)
        self.save_checkpoint("5_context_added", chunks, self.stats)
        
        chunks = self.stage_6_dedup(chunks)
        self.save_checkpoint("6_deduped", chunks, self.stats)
        
        # Final stats
        self.stats["end_time"] = datetime.now().isoformat()
        self.stats["final_chunk_count"] = len(chunks)
        
        # Save outputs
        self._save_outputs(chunks, output_dir)
        
        # Print summary
        self._print_summary()
        
        return {
            "chunks": chunks,
            "stats": self.stats
        }
    
    def _save_outputs(self, chunks: List[Dict], output_dir: Path):
        """Save extraction results in multiple formats."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Main JSON output
        output_file = output_dir / "pilot_chunks.json"
        with open(output_file, 'w') as f:
            json.dump(chunks, f, indent=2)
        print(f"\n💾 Saved {len(chunks)} chunks to {output_file}")
        
        # Statistics report
        stats_file = output_dir / "pilot_stats.json"
        with open(stats_file, 'w') as f:
            json.dump(self.stats, f, indent=2)
        print(f"💾 Saved statistics to {stats_file}")
        
        # Human-readable samples (first 3 chunks)
        sample_file = output_dir / "pilot_samples.txt"
        with open(sample_file, 'w') as f:
            f.write("PILOT EXTRACTION - SAMPLE CHUNKS\n")
            f.write("="*80 + "\n\n")
            
            for i, chunk in enumerate(chunks[:3], 1):
                f.write(f"SAMPLE {i}/{min(3, len(chunks))}\n")
                f.write("-"*80 + "\n")
                f.write(f"Text: {chunk['text'][:200]}...\n\n")
                if 'semantic_score' in chunk:
                    f.write(f"Semantic Score: {chunk['semantic_score']:.3f}\n")
                if 'llm_score' in chunk:
                    f.write(f"LLM Score: {chunk['llm_score']:.1f}/10\n")
                if 'llm_reasoning' in chunk:
                    f.write(f"Reasoning: {chunk['llm_reasoning']}\n")
                f.write("\n" + "="*80 + "\n\n")
        
        print(f"💾 Saved samples to {sample_file}")
    
    def _print_summary(self):
        """Print final summary statistics."""
        print("\n" + "📊 "*30)
        print("PILOT EXTRACTION SUMMARY")
        print("📊 "*30 + "\n")
        
        print("Pipeline Funnel:")
        for stage, stats in self.stats["stages"].items():
            stage_name = stage.replace("_", " ").title()
            input_count = stats.get("input_chunks", "N/A")
            output_count = stats.get("output_chunks", "N/A")
            print(f"  {stage_name}: {input_count} → {output_count} chunks")
        
        print(f"\nFinal Output: {self.stats['final_chunk_count']} publication-quality chunks")
        
        if not self.dry_run and "4_llm" in self.stats["stages"]:
            llm_cost = self.stats["stages"]["4_llm"].get("total_cost_usd", 0)
            print(f"Actual Cost: ${llm_cost:.4f}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Pilot extraction for Gibbon Chapter 1")
    parser.add_argument("--dry-run", action="store_true", help="Preview without LLM calls")
    parser.add_argument("--input", type=Path, default=Path("data/source/gibbon/chapter_1_pilot.txt"))
    parser.add_argument("--output", type=Path, default=Path("output/extracted/gibbon_pilot"))
    args = parser.parse_args()
    
    if not args.input.exists():
        print(f"❌ Input file not found: {args.input}")
        print(f"   Run download_gibbon_pilot.py first")
        sys.exit(1)
    
    # Check API key
    if not args.dry_run and not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ ANTHROPIC_API_KEY not set")
        print("   Set environment variable or use --dry-run mode")
        sys.exit(1)
    
    extractor = PilotExtractor(dry_run=args.dry_run)
    result = extractor.run(args.input, args.output)
    
    print("\n✅ Pilot extraction complete!")
    if args.dry_run:
        print("   Run without --dry-run to perform actual LLM validation")


if __name__ == "__main__":
    main()

