"""Simple deduplicator for extracted chunks."""

from typing import List, Dict, Any
from difflib import SequenceMatcher


def remove_duplicates(chunks: List[Dict[str, Any]], similarity_threshold: float = 0.85) -> List[Dict[str, Any]]:
    """
    Remove duplicate or near-duplicate chunks.
    
    Args:
        chunks: List of chunk dictionaries
        similarity_threshold: Similarity ratio (0-1) to consider duplicates
        
    Returns:
        List of unique chunks
    """
    if not chunks:
        return []
    
    unique_chunks = []
    seen_texts = []
    
    for chunk in chunks:
        text = chunk.get('text', '').strip()
        if not text:
            continue
        
        # Check for duplicates
        is_duplicate = False
        for seen_text in seen_texts:
            similarity = SequenceMatcher(None, text, seen_text).ratio()
            if similarity >= similarity_threshold:
                is_duplicate = True
                break
        
        if not is_duplicate:
            unique_chunks.append(chunk)
            seen_texts.append(text)
    
    return unique_chunks





