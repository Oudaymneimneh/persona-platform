"""
Step 2: Text Extraction

Extracts plain text from various formats (TXT, PDF, EPUB, HTML).

Tools selected (best-in-class):
- pdfplumber: Better than PyPDF2 for layout preservation
- ebooklib: Industry standard for EPUB
- BeautifulSoup4: Best HTML parser
- chardet: Automatic encoding detection

Mental models:
- Robustness Principle: Be conservative in what you send, liberal in what you accept
- Fail-safe: Always return something, even if extraction is partial
"""

import re
from pathlib import Path
from typing import Dict, Optional, List
import logging
import json

logger = logging.getLogger(__name__)


class TextExtractor:
    """
    Extracts text from multiple formats.
    
    Supported:
    - Plain text (.txt)
    - PDF (.pdf) - with pdfplumber
    - EPUB (.epub) - with ebooklib
    - HTML (.html, .htm) - with BeautifulSoup
    
    Handles:
    - Encoding detection
    - Layout preservation
    - Error recovery
    """
    
    def __init__(self, input_dir: str, output_dir: str):
        """
        Initialize extractor.
        
        Args:
            input_dir: Directory with raw files
            output_dir: Directory for extracted text
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("Extractor initialized")
    
    def extract_txt(self, file_path: Path) -> Optional[str]:
        """
        Extract from plain text file.
        
        Handles:
        - Multiple encodings (UTF-8, Latin-1, CP1252)
        - Automatic detection with chardet
        """
        try:
            # Try UTF-8 first (most common)
            try:
                text = file_path.read_text(encoding='utf-8')
                logger.info(f"Extracted as UTF-8: {file_path.name}")
                return text
            except UnicodeDecodeError:
                pass
            
            # Try Latin-1
            try:
                text = file_path.read_text(encoding='latin-1')
                logger.info(f"Extracted as Latin-1: {file_path.name}")
                return text
            except UnicodeDecodeError:
                pass
            
            # Try automatic detection
            try:
                import chardet
                raw_data = file_path.read_bytes()
                detected = chardet.detect(raw_data)
                encoding = detected['encoding']
                text = raw_data.decode(encoding)
                logger.info(f"Extracted as {encoding}: {file_path.name}")
                return text
            except:
                pass
            
            # Last resort: ignore errors
            text = file_path.read_text(encoding='utf-8', errors='ignore')
            logger.warning(f"Extracted with errors ignored: {file_path.name}")
            return text
            
        except Exception as e:
            logger.error(f"Failed to extract {file_path}: {e}")
            return None
    
    def extract_pdf(self, file_path: Path) -> Optional[str]:
        """
        Extract from PDF using pdfplumber.
        
        pdfplumber is better than PyPDF2 because:
        - Better table handling
        - Better layout preservation
        - More accurate text extraction
        """
        try:
            try:
                import pdfplumber
            except ImportError:
                logger.warning("pdfplumber not installed. Install with: pip install pdfplumber")
                return None
            
            text_parts = []
            
            with pdfplumber.open(file_path) as pdf:
                total_pages = len(pdf.pages)
                logger.info(f"Extracting {total_pages} pages from {file_path.name}")
                
                for i, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                    
                    if (i + 1) % 10 == 0:
                        logger.info(f"  Processed {i + 1}/{total_pages} pages")
            
            text = '\n\n'.join(text_parts)
            logger.info(f"✓ Extracted {len(text):,} chars from PDF")
            return text
            
        except Exception as e:
            logger.error(f"Failed to extract PDF {file_path}: {e}")
            return None
    
    def extract_epub(self, file_path: Path) -> Optional[str]:
        """
        Extract from EPUB using ebooklib.
        
        Handles:
        - HTML parsing within EPUB
        - Multiple chapters
        - Proper text ordering
        """
        try:
            try:
                from ebooklib import epub, ITEM_DOCUMENT
                from bs4 import BeautifulSoup
            except ImportError:
                logger.warning("ebooklib or beautifulsoup4 not installed")
                logger.warning("Install with: pip install ebooklib beautifulsoup4")
                return None
            
            book = epub.read_epub(str(file_path))
            text_parts = []
            
            for item in book.get_items():
                if item.get_type() == ITEM_DOCUMENT:
                    # Parse HTML content
                    soup = BeautifulSoup(item.get_content(), 'html.parser')
                    
                    # Extract text
                    text = soup.get_text()
                    
                    # Clean up extra whitespace
                    text = re.sub(r'\n\s*\n', '\n\n', text)
                    
                    text_parts.append(text)
            
            text = '\n\n'.join(text_parts)
            logger.info(f"✓ Extracted {len(text):,} chars from EPUB")
            return text
            
        except Exception as e:
            logger.error(f"Failed to extract EPUB {file_path}: {e}")
            return None
    
    def extract_html(self, file_path: Path) -> Optional[str]:
        """
        Extract from HTML using BeautifulSoup.
        
        Removes:
        - Scripts and styles
        - Navigation elements
        - Boilerplate
        """
        try:
            try:
                from bs4 import BeautifulSoup
            except ImportError:
                logger.warning("beautifulsoup4 not installed")
                logger.warning("Install with: pip install beautifulsoup4")
                return None
            
            html = file_path.read_text(encoding='utf-8')
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove scripts, styles, nav
            for element in soup(['script', 'style', 'nav', 'footer', 'header']):
                element.decompose()
            
            # Extract text
            text = soup.get_text()
            
            # Clean whitespace
            lines = [line.strip() for line in text.splitlines()]
            lines = [line for line in lines if line]
            text = '\n'.join(lines)
            
            logger.info(f"✓ Extracted {len(text):,} chars from HTML")
            return text
            
        except Exception as e:
            logger.error(f"Failed to extract HTML {file_path}: {e}")
            return None
    
    def extract_file(self, file_path: Path) -> Optional[Dict]:
        """
        Extract from any supported format.
        
        Auto-detects format from extension.
        """
        suffix = file_path.suffix.lower()
        
        extractors = {
            '.txt': self.extract_txt,
            '.pdf': self.extract_pdf,
            '.epub': self.extract_epub,
            '.html': self.extract_html,
            '.htm': self.extract_html
        }
        
        if suffix not in extractors:
            logger.warning(f"Unsupported format: {suffix}")
            return None
        
        logger.info(f"Extracting: {file_path.name}")
        
        text = extractors[suffix](file_path)
        
        if not text:
            return None
        
        return {
            'source_file': str(file_path),
            'format': suffix,
            'text': text,
            'char_count': len(text),
            'line_count': text.count('\n')
        }
    
    def extract_all(self) -> List[Dict]:
        """Extract from all files in input directory."""
        logger.info(f"Scanning: {self.input_dir}")
        
        # Find all supported files
        patterns = ['*.txt', '*.pdf', '*.epub', '*.html', '*.htm']
        files = []
        for pattern in patterns:
            files.extend(self.input_dir.glob(pattern))
        
        logger.info(f"Found {len(files)} files")
        
        results = []
        for file_path in files:
            result = self.extract_file(file_path)
            if result:
                # Save extracted text
                output_file = self.output_dir / f"{file_path.stem}_extracted.txt"
                output_file.write_text(result['text'])
                
                # Save metadata
                metadata_file = self.output_dir / f"{file_path.stem}_extraction_metadata.json"
                metadata = {k: v for k, v in result.items() if k != 'text'}
                metadata['output_file'] = str(output_file)
                metadata_file.write_text(json.dumps(metadata, indent=2))
                
                results.append(result)
                logger.info(f"✓ Saved: {output_file.name}")
        
        logger.info(f"✓ Extracted {len(results)}/{len(files)} files")
        return results


def main():
    """Main entry point."""
    print("=" * 80)
    print("STEP 2: TEXT EXTRACTION")
    print("=" * 80)
    print()
    
    extractor = TextExtractor(
        input_dir="/tmp/marcus-cognitive-ai/data/raw",
        output_dir="/tmp/marcus-cognitive-ai/data/extracted"
    )
    
    results = extractor.extract_all()
    
    print("\nExtraction complete!")
    print(f"  Extracted: {len(results)} files")
    print(f"  Total characters: {sum(r['char_count'] for r in results):,}")
    print()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()

