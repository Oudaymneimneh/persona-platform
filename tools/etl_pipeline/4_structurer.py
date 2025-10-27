"""
Step 4: Structure Detection

Auto-detects book/chapter/passage boundaries in classical texts.

Tools:
- Regex patterns for structure markers
- Statistical analysis for boundary detection
- Hierarchical parsing

Mental models:
- Pattern Recognition: Identify structural markers
- Statistical Inference: Use text statistics to detect boundaries
- Graceful Degradation: Return flat structure if hierarchical fails
"""

import re
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import json

logger = logging.getLogger(__name__)


class StructureDetector:
    """
    Detects hierarchical structure in philosophical texts.
    
    Detects:
    - Books/Parts
    - Chapters/Sections
    - Passages/Paragraphs
    - Numbered items
    """
    
    # Patterns for Meditations
    MEDITATIONS_PATTERNS = {
        'book': [
            r'(?:^|\n)BOOK\s+([IVX\d]+)',  # BOOK IV or BOOK 4
            r'(?:^|\n)Book\s+([IVX\d]+)',   # Book IV or Book 4
            r'(?:^|\n)THE\s+([IVX\d]+)(?:st|nd|rd|th)?\s+BOOK',
        ],
        'passage': [
            r'(?:^|\n)(\d+)\.\s+',  # 1. at start of line
            r'(?:^|\n)\[(\d+)\]',   # [1] at start of line
        ]
    }
    
    # Patterns for Seneca's Letters
    SENECA_PATTERNS = {
        'letter': [
            r'LETTER\s+([IVX\d]+)',
            r'EPISTLE\s+([IVX\d]+)',
        ]
    }
    
    # Patterns for Epictetus
    EPICTETUS_PATTERNS = {
        'book': [
            r'BOOK\s+([IVX\d]+)',
        ],
        'chapter': [
            r'CHAPTER\s+([IVX\d]+)',
        ]
    }
    
    def __init__(self, input_dir: str, output_dir: str):
        """
        Initialize structure detector.
        
        Args:
            input_dir: Directory with cleaned text
            output_dir: Directory for structured JSON
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("Structure detector initialized")
    
    def detect_meditations_structure(self, text: str) -> List[Dict]:
        """
        Detect structure in Meditations.
        
        Returns hierarchical structure:
        [
            {
                'book': 1,
                'passage': 1,
                'text': '...'
            },
            ...
        ]
        """
        passages = []
        
        # Find all book markers
        book_pattern = re.compile(r'BOOK\s+([IVX\d]+)', re.IGNORECASE)
        book_matches = list(book_pattern.finditer(text))
        
        logger.info(f"Found {len(book_matches)} books")
        
        for i, book_match in enumerate(book_matches):
            book_num = self._parse_number(book_match.group(1))
            book_start = book_match.end()
            
            # Find end of this book (start of next book or end of text)
            book_end = book_matches[i + 1].start() if i + 1 < len(book_matches) else len(text)
            book_text = text[book_start:book_end]
            
            # Find passages within this book
            passage_pattern = re.compile(r'(?:^|\n)(\d+)\.\s+', re.MULTILINE)
            passage_matches = list(passage_pattern.finditer(book_text))
            
            logger.info(f"  Book {book_num}: {len(passage_matches)} passages")
            
            for j, passage_match in enumerate(passage_matches):
                passage_num = int(passage_match.group(1))
                passage_start = passage_match.end()
                
                # Find end of this passage
                passage_end = passage_matches[j + 1].start() if j + 1 < len(passage_matches) else len(book_text)
                passage_text = book_text[passage_start:passage_end].strip()
                
                # Skip empty passages
                if not passage_text or len(passage_text) < 10:
                    continue
                
                passages.append({
                    'id': f'med_{book_num}_{passage_num}',
                    'book': book_num,
                    'passage': passage_num,
                    'text': passage_text,
                    'char_count': len(passage_text),
                    'source': 'Meditations'
                })
        
        logger.info(f"✓ Extracted {len(passages)} passages total")
        return passages
    
    def detect_seneca_structure(self, text: str) -> List[Dict]:
        """
        Detect structure in Seneca's Letters.
        
        Each letter is a self-contained unit.
        """
        letters = []
        
        # Find all letter markers
        letter_pattern = re.compile(r'(?:LETTER|EPISTLE)\s+([IVX\d]+)', re.IGNORECASE)
        letter_matches = list(letter_pattern.finditer(text))
        
        logger.info(f"Found {len(letter_matches)} letters")
        
        for i, letter_match in enumerate(letter_matches):
            letter_num = self._parse_number(letter_match.group(1))
            letter_start = letter_match.end()
            
            # Find end of this letter
            letter_end = letter_matches[i + 1].start() if i + 1 < len(letter_matches) else len(text)
            letter_text = text[letter_start:letter_end].strip()
            
            # Skip empty letters
            if not letter_text or len(letter_text) < 50:
                continue
            
            letters.append({
                'id': f'seneca_letter_{letter_num}',
                'letter': letter_num,
                'text': letter_text,
                'char_count': len(letter_text),
                'source': 'Seneca Letters'
            })
        
        logger.info(f"✓ Extracted {len(letters)} letters")
        return letters
    
    def detect_epictetus_structure(self, text: str) -> List[Dict]:
        """
        Detect structure in Epictetus Discourses.
        
        Has both books and chapters.
        """
        passages = []
        
        # Find all book markers
        book_pattern = re.compile(r'BOOK\s+([IVX\d]+)', re.IGNORECASE)
        book_matches = list(book_pattern.finditer(text))
        
        logger.info(f"Found {len(book_matches)} books")
        
        for i, book_match in enumerate(book_matches):
            book_num = self._parse_number(book_match.group(1))
            book_start = book_match.end()
            book_end = book_matches[i + 1].start() if i + 1 < len(book_matches) else len(text)
            book_text = text[book_start:book_end]
            
            # Find chapters within this book
            chapter_pattern = re.compile(r'CHAPTER\s+([IVX\d]+)', re.IGNORECASE)
            chapter_matches = list(chapter_pattern.finditer(book_text))
            
            logger.info(f"  Book {book_num}: {len(chapter_matches)} chapters")
            
            for j, chapter_match in enumerate(chapter_matches):
                chapter_num = self._parse_number(chapter_match.group(1))
                chapter_start = chapter_match.end()
                chapter_end = chapter_matches[j + 1].start() if j + 1 < len(chapter_matches) else len(book_text)
                chapter_text = book_text[chapter_start:chapter_end].strip()
                
                if not chapter_text or len(chapter_text) < 50:
                    continue
                
                passages.append({
                    'id': f'epictetus_{book_num}_{chapter_num}',
                    'book': book_num,
                    'chapter': chapter_num,
                    'text': chapter_text,
                    'char_count': len(chapter_text),
                    'source': 'Epictetus Discourses'
                })
        
        logger.info(f"✓ Extracted {len(passages)} passages")
        return passages
    
    def detect_generic_structure(self, text: str, source_name: str) -> List[Dict]:
        """
        Generic paragraph-based structure detection.
        
        Fallback when no specific structure is detected.
        """
        # Split by double newlines (paragraphs)
        paragraphs = text.split('\n\n')
        
        passages = []
        for i, para in enumerate(paragraphs, 1):
            para = para.strip()
            
            # Skip very short paragraphs
            if len(para) < 50:
                continue
            
            passages.append({
                'id': f'{source_name.lower().replace(" ", "_")}_{i}',
                'paragraph': i,
                'text': para,
                'char_count': len(para),
                'source': source_name
            })
        
        logger.info(f"✓ Extracted {len(passages)} paragraphs")
        return passages
    
    def detect_structure(self, file_path: Path) -> List[Dict]:
        """
        Auto-detect structure based on content.
        
        Tries specific patterns first, falls back to generic.
        """
        logger.info(f"Analyzing structure: {file_path.name}")
        
        text = file_path.read_text(encoding='utf-8')
        
        # Determine source type from filename or content
        filename_lower = file_path.name.lower()
        
        if 'meditations' in filename_lower or 'marcus' in filename_lower:
            logger.info("Detected: Meditations")
            return self.detect_meditations_structure(text)
        
        elif 'seneca' in filename_lower or 'letter' in filename_lower:
            logger.info("Detected: Seneca")
            return self.detect_seneca_structure(text)
        
        elif 'epictetus' in filename_lower or 'discourse' in filename_lower:
            logger.info("Detected: Epictetus")
            return self.detect_epictetus_structure(text)
        
        else:
            # Try to detect from content
            if 'BOOK I' in text or 'BOOK 1' in text:
                if 'CHAPTER' in text:
                    logger.info("Detected: Book/Chapter structure (Epictetus-like)")
                    return self.detect_epictetus_structure(text)
                else:
                    logger.info("Detected: Book/Passage structure (Meditations-like)")
                    return self.detect_meditations_structure(text)
            
            elif 'LETTER' in text or 'EPISTLE' in text:
                logger.info("Detected: Letter structure (Seneca-like)")
                return self.detect_seneca_structure(text)
            
            else:
                logger.info("Using generic paragraph structure")
                source_name = file_path.stem.replace('_cleaned', '')
                return self.detect_generic_structure(text, source_name)
    
    def _parse_number(self, num_str: str) -> int:
        """Parse Roman or Arabic numeral."""
        # Try Arabic first
        try:
            return int(num_str)
        except ValueError:
            pass
        
        # Try Roman
        roman_values = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
        num_str = num_str.upper()
        
        result = 0
        prev_value = 0
        
        for char in reversed(num_str):
            value = roman_values.get(char, 0)
            if value < prev_value:
                result -= value
            else:
                result += value
            prev_value = value
        
        return result
    
    def structure_all(self) -> Dict:
        """Structure all cleaned text files."""
        logger.info(f"Scanning: {self.input_dir}")
        
        files = list(self.input_dir.glob('*_cleaned.txt'))
        logger.info(f"Found {len(files)} files")
        
        all_passages = []
        
        for file_path in files:
            passages = self.detect_structure(file_path)
            all_passages.extend(passages)
            logger.info(f"✓ Structured: {file_path.name}")
        
        # Save structured data
        output_file = self.output_dir / "structured_passages.json"
        output_file.write_text(json.dumps(all_passages, indent=2, ensure_ascii=False))
        
        # Save summary
        summary = {
            'total_passages': len(all_passages),
            'total_chars': sum(p['char_count'] for p in all_passages),
            'sources': list(set(p['source'] for p in all_passages)),
            'avg_passage_length': sum(p['char_count'] for p in all_passages) / len(all_passages) if all_passages else 0
        }
        
        summary_file = self.output_dir / "structure_summary.json"
        summary_file.write_text(json.dumps(summary, indent=2))
        
        logger.info(f"✓ Structured {len(all_passages)} passages")
        logger.info(f"✓ Saved to: {output_file}")
        
        return summary


def main():
    """Main entry point."""
    print("=" * 80)
    print("STEP 4: STRUCTURE DETECTION")
    print("=" * 80)
    print()
    
    structurer = StructureDetector(
        input_dir="/tmp/marcus-cognitive-ai/data/cleaned",
        output_dir="/tmp/marcus-cognitive-ai/data/structured"
    )
    
    summary = structurer.structure_all()
    
    print("\nStructure detection complete!")
    print(f"  Total passages: {summary['total_passages']}")
    print(f"  Total characters: {summary['total_chars']:,}")
    print(f"  Average passage length: {summary['avg_passage_length']:.0f} chars")
    print(f"\nSources detected:")
    for source in summary['sources']:
        print(f"  • {source}")
    print()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()

