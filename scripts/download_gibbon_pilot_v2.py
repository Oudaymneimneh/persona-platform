#!/usr/bin/env python3
"""
Download actual Marcus Aurelius content from Gibbon Volume 1.
Target: Chapters 1, 3, 4 (Antonine era and Marcus's reign)
"""

import os
import re
import urllib.request
from pathlib import Path

# Project Gutenberg URLs for complete volume
VOLUME_1_URL = "https://www.gutenberg.org/files/25717/25717-0.txt"

def extract_marcus_chapters(content: str) -> str:
    """
    Extract chapters mentioning Marcus Aurelius from Volume 1.
    Focus on Chapters 1 (Antonines), 3 (Marcus's character), 4 (persecutions).
    """
    
    # Try to find Chapter I through Chapter V
    # Marcus is primarily in Chapters I, III, and IV
    
    # Pattern to find chapter starts
    # Gibbon uses: "Chapter I: Description Of The Extent..."
    chapter_pattern = r'Chapter ([IVXLC]+):.*?(?=Chapter [IVXLC]+:|$)'
    
    matches = list(re.finditer(chapter_pattern, content, re.DOTALL | re.IGNORECASE))
    
    if not matches:
        return None
    
    # Extract first 4 chapters (I-IV) which cover Marcus
    target_chapters = []
    for match in matches[:4]:  # First 4 chapters
        chapter_text = match.group(0)
        chapter_num = match.group(1)
        
        # Check if Marcus is mentioned
        if any(name in chapter_text for name in ['Marcus', 'Antoninus', 'Aurelius']):
            print(f"  ✓ Chapter {chapter_num}: Contains Marcus content ({len(chapter_text.split())} words)")
            target_chapters.append(chapter_text)
    
    if target_chapters:
        return "\n\n".join(target_chapters)
    
    return None


def download_marcus_content(output_dir: Path) -> Path:
    """Download and extract Marcus Aurelius chapters from Volume 1."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Download full volume
    print("📥 Downloading Volume 1 from Project Gutenberg...")
    volume_path = output_dir / "volume_1_full.txt"
    
    if not volume_path.exists():
        urllib.request.urlretrieve(VOLUME_1_URL, volume_path)
        print(f"   Saved to {volume_path}")
    else:
        print(f"   Already exists: {volume_path}")
    
    # Read content
    print("\n📖 Reading volume...")
    with open(volume_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find start of actual content (after Project Gutenberg header)
    start_marker = "*** START OF THE PROJECT GUTENBERG EBOOK"
    start_idx = content.find(start_marker)
    
    if start_idx == -1:
        print("⚠ Could not find content start marker")
        content_start = 0
    else:
        # Find first "Chapter" after the marker
        chapter_start = content.find("Chapter I", start_idx)
        if chapter_start != -1:
            content_start = chapter_start
        else:
            content_start = start_idx + len(start_marker)
    
    # Extract just the relevant portion for extraction
    working_content = content[content_start:content_start + 500000]  # First ~500KB should include first chapters
    
    print("\n🔍 Extracting Marcus Aurelius chapters...")
    marcus_text = extract_marcus_chapters(working_content)
    
    if not marcus_text:
        print("⚠ Could not automatically extract chapters, using first 50K words")
        # Fallback: take first substantial chunk
        words = working_content.split()
        marcus_text = " ".join(words[:50000])
    
    # Save extracted content
    output_path = output_dir / "marcus_chapters_pilot.txt"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(marcus_text)
    
    word_count = len(marcus_text.split())
    print(f"\n✅ Extracted Marcus Aurelius content:")
    print(f"   Words: {word_count:,}")
    print(f"   Location: {output_path}")
    
    # Quick validation
    marcus_mentions = marcus_text.count("Marcus")
    aurelius_mentions = marcus_text.count("Aurelius")
    antoninus_mentions = marcus_text.count("Antoninus")
    
    print(f"\n📊 Content validation:")
    print(f"   'Marcus' mentioned: {marcus_mentions} times")
    print(f"   'Aurelius' mentioned: {aurelius_mentions} times")
    print(f"   'Antoninus' mentioned: {antoninus_mentions} times")
    
    if marcus_mentions < 5:
        print("   ⚠ WARNING: Low Marcus mentions, may need manual verification")
    
    return output_path


if __name__ == "__main__":
    output_dir = Path("data/source/gibbon")
    output_path = download_marcus_content(output_dir)
    
    print(f"\n✅ Pilot data ready for extraction")
    print(f"   Run: python scripts/extract_gibbon_pilot_simple.py")





