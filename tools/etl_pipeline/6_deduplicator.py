"""
Step 6: Deduplication

Removes exact and near-duplicate passages.

Tools:
- datasketch: MinHash LSH for efficient similarity detection at scale
- difflib: Sequence matching for final verification
- hashlib: Fast exact duplicate detection

Mental models:
- Precision vs Recall: Prefer false negatives over false positives
- Two-phase filtering: Fast exact match, then expensive similarity check
- Explainability: Track why duplicates were removed
"""

import logging
from pathlib import Path
from typing import Dict, List, Set, Tuple
import json
import hashlib
from collections import defaultdict

logger = logging.getLogger(__name__)


class Deduplicator:
    """
    Removes duplicate and near-duplicate passages.
    
    Uses two-phase approach:
    1. Exact duplicates: Hash-based (fast)
    2. Near-duplicates: MinHash LSH (scalable)
    """
    
    def __init__(
        self, 
        input_dir: str, 
        output_dir: str,
        similarity_threshold: float = 0.85
    ):
        """
        Initialize deduplicator.
        
        Args:
            input_dir: Directory with enriched passages
            output_dir: Directory for deduplicated passages
            similarity_threshold: Similarity above this = duplicate (0.0-1.0)
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.similarity_threshold = similarity_threshold
        
        # Try to load datasketch
        self.has_datasketch = False
        try:
            from datasketch import MinHash, MinHashLSH
            self.MinHash = MinHash
            self.MinHashLSH = MinHashLSH
            self.has_datasketch = True
            logger.info("✓ Using MinHash LSH for near-duplicate detection")
        except ImportError:
            logger.warning("datasketch not installed - using simpler method")
            logger.warning("Install with: pip install datasketch")
        
        logger.info(f"Deduplicator initialized (threshold: {similarity_threshold})")
    
    def normalize_text(self, text: str) -> str:
        """
        Normalize text for comparison.
        
        Removes:
        - Extra whitespace
        - Punctuation
        - Case differences
        """
        import re
        
        # Lowercase
        text = text.lower()
        
        # Remove punctuation
        text = re.sub(r'[^\w\s]', '', text)
        
        # Normalize whitespace
        text = ' '.join(text.split())
        
        return text
    
    def find_exact_duplicates(self, passages: List[Dict]) -> Tuple[List[Dict], Dict]:
        """
        Find exact duplicates using hashing.
        
        Fast O(n) operation.
        
        Returns:
            (unique_passages, duplicate_info)
        """
        logger.info("Finding exact duplicates...")
        
        hash_to_passage = {}
        duplicates = defaultdict(list)
        unique_passages = []
        
        for passage in passages:
            # Normalize and hash
            normalized = self.normalize_text(passage['text'])
            text_hash = hashlib.md5(normalized.encode()).hexdigest()
            
            if text_hash in hash_to_passage:
                # Duplicate found
                original = hash_to_passage[text_hash]
                duplicates[original['id']].append(passage['id'])
                logger.debug(f"  Exact duplicate: {passage['id']} = {original['id']}")
            else:
                # Unique
                hash_to_passage[text_hash] = passage
                unique_passages.append(passage)
        
        duplicate_info = {
            'exact_duplicates': len(passages) - len(unique_passages),
            'duplicate_pairs': dict(duplicates)
        }
        
        logger.info(f"  Found {duplicate_info['exact_duplicates']} exact duplicates")
        logger.info(f"  Kept {len(unique_passages)} unique passages")
        
        return unique_passages, duplicate_info
    
    def find_near_duplicates_minhash(self, passages: List[Dict]) -> Tuple[List[Dict], Dict]:
        """
        Find near-duplicates using MinHash LSH.
        
        Efficient for large datasets.
        MinHash = approximate Jaccard similarity
        LSH = fast nearest neighbor search
        """
        if not self.has_datasketch:
            logger.warning("Skipping near-duplicate detection (no datasketch)")
            return passages, {'near_duplicates': 0}
        
        logger.info("Finding near-duplicates with MinHash LSH...")
        
        # Create LSH index
        lsh = self.MinHashLSH(threshold=self.similarity_threshold, num_perm=128)
        
        # Create MinHash for each passage
        minhashes = {}
        for passage in passages:
            # Create MinHash
            m = self.MinHash(num_perm=128)
            
            # Add words (shingles)
            normalized = self.normalize_text(passage['text'])
            words = normalized.split()
            for word in words:
                m.update(word.encode('utf-8'))
            
            minhashes[passage['id']] = m
            lsh.insert(passage['id'], m)
        
        # Find duplicates
        duplicates = defaultdict(list)
        seen = set()
        
        for passage in passages:
            passage_id = passage['id']
            
            if passage_id in seen:
                continue
            
            # Query LSH for similar passages
            similar = lsh.query(minhashes[passage_id])
            
            if len(similar) > 1:
                # Found similar passages
                for similar_id in similar:
                    if similar_id != passage_id:
                        duplicates[passage_id].append(similar_id)
                        seen.add(similar_id)
                        logger.debug(f"  Near-duplicate: {similar_id} ≈ {passage_id}")
        
        # Keep only unique passages
        unique_passages = [p for p in passages if p['id'] not in seen]
        
        duplicate_info = {
            'near_duplicates': len(passages) - len(unique_passages),
            'duplicate_groups': dict(duplicates)
        }
        
        logger.info(f"  Found {duplicate_info['near_duplicates']} near-duplicates")
        logger.info(f"  Kept {len(unique_passages)} unique passages")
        
        return unique_passages, duplicate_info
    
    def find_near_duplicates_simple(self, passages: List[Dict]) -> Tuple[List[Dict], Dict]:
        """
        Simple near-duplicate detection using word overlap.
        
        Fallback when MinHash not available.
        """
        logger.info("Finding near-duplicates with word overlap...")
        
        duplicates = defaultdict(list)
        seen = set()
        unique_passages = []
        
        for i, passage1 in enumerate(passages):
            if passage1['id'] in seen:
                continue
            
            # Normalize text
            text1 = set(self.normalize_text(passage1['text']).split())
            
            # Compare with remaining passages
            for j in range(i + 1, len(passages)):
                passage2 = passages[j]
                
                if passage2['id'] in seen:
                    continue
                
                text2 = set(self.normalize_text(passage2['text']).split())
                
                # Calculate Jaccard similarity
                intersection = len(text1 & text2)
                union = len(text1 | text2)
                similarity = intersection / union if union > 0 else 0
                
                if similarity >= self.similarity_threshold:
                    duplicates[passage1['id']].append(passage2['id'])
                    seen.add(passage2['id'])
                    logger.debug(f"  Similar ({similarity:.2f}): {passage2['id']} ≈ {passage1['id']}")
            
            unique_passages.append(passage1)
        
        duplicate_info = {
            'near_duplicates': len(passages) - len(unique_passages),
            'duplicate_groups': dict(duplicates)
        }
        
        logger.info(f"  Found {duplicate_info['near_duplicates']} near-duplicates")
        logger.info(f"  Kept {len(unique_passages)} unique passages")
        
        return unique_passages, duplicate_info
    
    def deduplicate(self, passages: List[Dict]) -> Tuple[List[Dict], Dict]:
        """
        Full deduplication pipeline.
        
        Two phases:
        1. Exact duplicates (fast)
        2. Near-duplicates (slower but more thorough)
        """
        logger.info(f"Starting deduplication of {len(passages)} passages...")
        
        # Phase 1: Exact duplicates
        passages, exact_info = self.find_exact_duplicates(passages)
        
        # Phase 2: Near-duplicates
        if self.has_datasketch:
            passages, near_info = self.find_near_duplicates_minhash(passages)
        else:
            passages, near_info = self.find_near_duplicates_simple(passages)
        
        # Combine info
        dedup_info = {
            'original_count': len(passages) + exact_info['exact_duplicates'] + near_info['near_duplicates'],
            'exact_duplicates_removed': exact_info['exact_duplicates'],
            'near_duplicates_removed': near_info['near_duplicates'],
            'final_count': len(passages),
            'exact_duplicate_pairs': exact_info.get('duplicate_pairs', {}),
            'near_duplicate_groups': near_info.get('duplicate_groups', {})
        }
        
        logger.info("\nDeduplication summary:")
        logger.info(f"  Original: {dedup_info['original_count']} passages")
        logger.info(f"  Exact duplicates removed: {dedup_info['exact_duplicates_removed']}")
        logger.info(f"  Near-duplicates removed: {dedup_info['near_duplicates_removed']}")
        logger.info(f"  Final: {dedup_info['final_count']} passages")
        logger.info(f"  Reduction: {(dedup_info['original_count'] - dedup_info['final_count']) / dedup_info['original_count'] * 100:.1f}%")
        
        return passages, dedup_info
    
    def deduplicate_all(self) -> List[Dict]:
        """Deduplicate all enriched passages."""
        logger.info(f"Loading enriched passages from: {self.input_dir}")
        
        # Load enriched data
        input_file = self.input_dir / "enriched_passages.json"
        if not input_file.exists():
            logger.error(f"Enriched passages not found: {input_file}")
            return []
        
        passages = json.loads(input_file.read_text())
        logger.info(f"Loaded {len(passages)} passages")
        
        # Deduplicate
        unique_passages, dedup_info = self.deduplicate(passages)
        
        # Save deduplicated data
        output_file = self.output_dir / "final_passages.json"
        output_file.write_text(json.dumps(unique_passages, indent=2, ensure_ascii=False))
        
        # Save deduplication info
        info_file = self.output_dir / "deduplication_info.json"
        info_file.write_text(json.dumps(dedup_info, indent=2))
        
        logger.info(f"✓ Saved {len(unique_passages)} unique passages")
        logger.info(f"✓ Saved to: {output_file}")
        
        return unique_passages


def main():
    """Main entry point."""
    print("=" * 80)
    print("STEP 6: DEDUPLICATION")
    print("=" * 80)
    print()
    
    deduplicator = Deduplicator(
        input_dir="/tmp/marcus-cognitive-ai/data/enriched",
        output_dir="/tmp/marcus-cognitive-ai/data/final",
        similarity_threshold=0.85  # 85% similar = duplicate
    )
    
    passages = deduplicator.deduplicate_all()
    
    print("\nDeduplication complete!")
    print(f"  Final unique passages: {len(passages)}")
    print()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()

