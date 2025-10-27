"""
Step 3: Text Cleaning

Removes noise, fixes encoding, normalizes text.

Tools selected:
- ftfy: Fixes text for you (best encoding fixer)
- unidecode: Unicode → ASCII when needed
- regex: Pattern matching

Mental models:
- Robustness: Handle all edge cases
- Reversibility: Keep original, save cleaned separately
- Idempotence: Running twice produces same result
"""

import re
import logging
from pathlib import Path
from typing import Dict, List
import json

logger = logging.getLogger(__name__)


class TextCleaner:
    """
    Cleans and normalizes extracted text.
    
    Operations:
    1. Fix encoding issues (é → é)
    2. Remove Project Gutenberg boilerplate
    3. Normalize whitespace
    4. Fix punctuation
    5. Remove page numbers
    6. Fix hyphenation across lines
    """
    
    # Gutenberg boilerplate patterns to remove
    GUTENBERG_START_PATTERNS = [
        r'\*\*\* START OF (?:THIS|THE) PROJECT GUTENBERG.*?\*\*\*',
        r'Produced by.*?(?:\n\n|\Z)',
        r'This eBook is for the use of anyone.*?(?:\n\n|\Z)',
        r'Project Gutenberg License.*?(?:\n\n|\Z)',
    ]
    
    GUTENBERG_END_PATTERNS = [
        r'\*\*\* END OF (?:THIS|THE) PROJECT GUTENBERG.*?\*\*\*.*',
        r'End of (?:the )?Project Gutenberg.*',
    ]
    
    def __init__(self, input_dir: str, output_dir: str):
        """
        Initialize cleaner.
        
        Args:
            input_dir: Directory with extracted text
            output_dir: Directory for cleaned text
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("Cleaner initialized")
    
    def clean_text(self, text: str) -> str:
        """
        Clean text through multiple passes.
        
        Order matters: Each step prepares for the next.
        """
        # Step 1: Fix encoding issues
        text = self._fix_encoding(text)
        
        # Step 2: Remove Gutenberg boilerplate
        text = self._remove_gutenberg_boilerplate(text)
        
        # Step 3: Fix hyphenation across lines
        text = self._fix_hyphenation(text)
        
        # Step 4: Normalize quotes and dashes
        text = self._normalize_punctuation(text)
        
        # Step 5: Remove page numbers
        text = self._remove_page_numbers(text)
        
        # Step 6: Normalize whitespace
        text = self._normalize_whitespace(text)
        
        # Step 7: Remove excessive blank lines
        text = self._normalize_paragraphs(text)
        
        return text
    
    def _fix_encoding(self, text: str) -> str:
        """
        Fix encoding issues using ftfy.
        
        ftfy fixes common issues like:
        - â€™ → '
        - Ã© → é
        - And hundreds more
        """
        try:
            import ftfy
            fixed = ftfy.fix_text(text)
            logger.debug("Fixed encoding with ftfy")
            return fixed
        except ImportError:
            logger.warning("ftfy not installed, skipping encoding fixes")
            logger.warning("Install with: pip install ftfy")
            return text
    
    def _remove_gutenberg_boilerplate(self, text: str) -> str:
        """
        Remove Project Gutenberg headers/footers.
        
        These are legal notices, not content.
        """
        # Remove start boilerplate
        for pattern in self.GUTENBERG_START_PATTERNS:
            text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove end boilerplate
        for pattern in self.GUTENBERG_END_PATTERNS:
            text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
        
        logger.debug("Removed Gutenberg boilerplate")
        return text
    
    def _fix_hyphenation(self, text: str) -> str:
        """
        Fix words split across lines with hyphens.
        
        Example:
        "philoso-
        phy" → "philosophy"
        """
        # Pattern: word-hyphen-newline-word
        text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)
        logger.debug("Fixed hyphenation")
        return text
    
    def _normalize_punctuation(self, text: str) -> str:
        """
        Normalize quotes, dashes, apostrophes.
        
        Converts smart quotes to straight quotes for consistency.
        """
        # Normalize quotes
        text = text.replace('"', '"').replace('"', '"')  # Smart double quotes
        text = text.replace(''', "'").replace(''', "'")  # Smart single quotes
        
        # Normalize dashes
        text = text.replace('—', '--')  # Em dash
        text = text.replace('–', '-')   # En dash
        
        # Normalize ellipsis
        text = text.replace('…', '...')
        
        logger.debug("Normalized punctuation")
        return text
    
    def _remove_page_numbers(self, text: str) -> str:
        """
        Remove page numbers and headers.
        
        Patterns:
        - "Page 123"
        - "[123]"
        - Standalone numbers on lines
        """
        # "Page N" or "PAGE N"
        text = re.sub(r'^Page\s+\d+\s*$', '', text, flags=re.MULTILINE | re.IGNORECASE)
        
        # [N] at start of line
        text = re.sub(r'^\[\d+\]\s*$', '', text, flags=re.MULTILINE)
        
        # Standalone numbers (be careful not to remove content)
        text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
        
        logger.debug("Removed page numbers")
        return text
    
    def _normalize_whitespace(self, text: str) -> str:
        """
        Normalize whitespace.
        
        - Remove trailing spaces
        - Normalize spaces to single space
        - Keep paragraph breaks
        """
        # Remove trailing spaces from lines
        text = re.sub(r' +$', '', text, flags=re.MULTILINE)
        
        # Remove leading spaces from lines (but not indentation for quotes)
        # Only remove if it's just spaces
        text = re.sub(r'^[ \t]+', '', text, flags=re.MULTILINE)
        
        # Normalize multiple spaces to single space (but keep newlines)
        text = re.sub(r'[^\S\n]+', ' ', text)
        
        logger.debug("Normalized whitespace")
        return text
    
    def _normalize_paragraphs(self, text: str) -> str:
        """
        Normalize paragraph breaks.
        
        - Remove excessive blank lines (3+ → 2)
        - Keep double newline for paragraph breaks
        """
        # Multiple blank lines → two newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Remove blank lines at start/end
        text = text.strip()
        
        logger.debug("Normalized paragraphs")
        return text
    
    def clean_file(self, file_path: Path) -> Dict:
        """Clean a single file."""
        logger.info(f"Cleaning: {file_path.name}")
        
        # Read original
        original_text = file_path.read_text(encoding='utf-8')
        original_size = len(original_text)
        
        # Clean
        cleaned_text = self.clean_text(original_text)
        cleaned_size = len(cleaned_text)
        
        # Calculate metrics
        reduction = original_size - cleaned_size
        reduction_pct = (reduction / original_size * 100) if original_size > 0 else 0
        
        logger.info(f"  Original: {original_size:,} chars")
        logger.info(f"  Cleaned: {cleaned_size:,} chars")
        logger.info(f"  Reduced: {reduction:,} chars ({reduction_pct:.1f}%)")
        
        # Save cleaned text
        output_file = self.output_dir / f"{file_path.stem}_cleaned.txt"
        output_file.write_text(cleaned_text, encoding='utf-8')
        
        return {
            'input_file': str(file_path),
            'output_file': str(output_file),
            'original_size': original_size,
            'cleaned_size': cleaned_size,
            'reduction': reduction,
            'reduction_pct': reduction_pct
        }
    
    def clean_all(self) -> List[Dict]:
        """Clean all extracted text files."""
        logger.info(f"Scanning: {self.input_dir}")
        
        # Find all txt files
        files = list(self.input_dir.glob('*_extracted.txt'))
        logger.info(f"Found {len(files)} files to clean")
        
        results = []
        for file_path in files:
            result = self.clean_file(file_path)
            results.append(result)
            logger.info(f"✓ Cleaned: {file_path.name}")
        
        # Save summary
        summary_file = self.output_dir / "cleaning_summary.json"
        summary = {
            'total_files': len(results),
            'total_original_size': sum(r['original_size'] for r in results),
            'total_cleaned_size': sum(r['cleaned_size'] for r in results),
            'total_reduction': sum(r['reduction'] for r in results),
            'files': results
        }
        summary_file.write_text(json.dumps(summary, indent=2))
        
        logger.info(f"✓ Cleaned {len(results)} files")
        return results


def main():
    """Main entry point."""
    print("=" * 80)
    print("STEP 3: TEXT CLEANING")
    print("=" * 80)
    print()
    
    cleaner = TextCleaner(
        input_dir="/tmp/marcus-cognitive-ai/data/extracted",
        output_dir="/tmp/marcus-cognitive-ai/data/cleaned"
    )
    
    results = cleaner.clean_all()
    
    print("\nCleaning complete!")
    print(f"  Cleaned: {len(results)} files")
    
    if results:
        total_original = sum(r['original_size'] for r in results)
        total_cleaned = sum(r['cleaned_size'] for r in results)
        total_reduction = total_original - total_cleaned
        reduction_pct = (total_reduction / total_original * 100) if total_original > 0 else 0
        
        print(f"  Original size: {total_original:,} chars")
        print(f"  Cleaned size: {total_cleaned:,} chars")
        print(f"  Removed: {total_reduction:,} chars ({reduction_pct:.1f}%)")
    print()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()

