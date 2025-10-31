#!/usr/bin/env python3
"""
Download Chapter 1 of Gibbon Volume 1 for pilot extraction.
Small sample to validate pipeline before full run.
"""

import os
import re
import urllib.request
from pathlib import Path

# Project Gutenberg URLs
VOLUME_1_URL = "https://www.gutenberg.org/files/25717/25717-0.txt"

def download_chapter_1(output_dir: Path) -> Path:
    """Download and extract just Chapter 1 from Volume 1."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Download full volume
    print("Downloading Volume 1 from Project Gutenberg...")
    volume_path = output_dir / "volume_1_full.txt"
    
    urllib.request.urlretrieve(VOLUME_1_URL, volume_path)
    print(f"✓ Downloaded to {volume_path}")
    
    # Read and extract Chapter 1
    with open(volume_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find Chapter 1 boundaries
    # Gibbon chapters start with "CHAPTER I." or similar
    chapter_pattern = r'(CHAPTER I\..*?)(?=CHAPTER II\.|$)'
    match = re.search(chapter_pattern, content, re.DOTALL | re.IGNORECASE)
    
    if not match:
        print("⚠ Could not find Chapter 1, saving first 30K characters as sample")
        # Fallback: just take first chunk of text after Project Gutenberg header
        start_marker = "*** START OF THE PROJECT GUTENBERG EBOOK"
        start_idx = content.find(start_marker)
        if start_idx != -1:
            chapter_1 = content[start_idx:start_idx + 30000]
        else:
            chapter_1 = content[:30000]
    else:
        chapter_1 = match.group(1)
    
    # Save Chapter 1 only
    chapter_path = output_dir / "chapter_1_pilot.txt"
    with open(chapter_path, 'w', encoding='utf-8') as f:
        f.write(chapter_1)
    
    word_count = len(chapter_1.split())
    print(f"✓ Extracted Chapter 1: {word_count:,} words")
    print(f"✓ Saved to {chapter_path}")
    
    return chapter_path

if __name__ == "__main__":
    output_dir = Path("data/source/gibbon")
    chapter_path = download_chapter_1(output_dir)
    print(f"\n✅ Pilot data ready for extraction")
    print(f"   Location: {chapter_path}")





