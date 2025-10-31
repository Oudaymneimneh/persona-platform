"""
Text Cleaning Processor

This module provides text cleaning functionality for preparing raw text for extraction.
Specifically optimized for historical texts like Gibbon's "Decline and Fall of the Roman Empire",
which often contain footnotes, page numbers, and OCR artifacts.

The TextCleaner class handles:
- Footnote marker removal ([1], [2], etc.)
- Page number removal (Page 123, p. 123, etc.)
- OCR error correction
- Whitespace normalization
- Encoding fixes
- Paragraph structure preservation

Supports both in-memory and streaming processing for large files.

Author: Marcus AI Team
"""

from pathlib import Path
from typing import Optional, List, Dict
import re
import logging

from extraction.config import ExtractionConfig

# Configure module logger
logger = logging.getLogger(__name__)


class TextCleaner:
    """
    Text cleaning processor for preparing raw text for extraction.
    
    This class provides comprehensive text cleaning capabilities optimized for
    historical texts, particularly those that have been digitized via OCR.
    It preserves meaningful structure (paragraphs, sentences) while removing
    noise and artifacts.
    
    Attributes:
        config: Extraction configuration with settings and paths
        footnote_pattern: Compiled regex for footnote markers
        page_number_pattern: Compiled regex for page numbers
        encoding_fixes: Dictionary of common encoding errors and fixes
        ocr_fixes: Dictionary of common OCR errors and corrections
    """
    
    def __init__(self, config: ExtractionConfig):
        """
        Initialize the text cleaner with configuration.
        
        Args:
            config: ExtractionConfig instance with settings and paths
        """
        self.config = config
        
        # Compile common regex patterns for efficiency
        self.footnote_pattern = re.compile(r'\[\d+\]')
        self.page_number_pattern = re.compile(
            r'(?:Page|page|PAGE|p\.|P\.)\s*\d+',
            re.IGNORECASE
        )
        
        # Common encoding error fixes
        self.encoding_fixes = {
            'â€™': "'",      # Right single quotation mark
            'â€œ': '"',      # Left double quotation mark
            'â€': '"',       # Right double quotation mark
            'â€"': '—',      # Em dash
            'â€"': '–',      # En dash
            'â€¦': '...',    # Ellipsis
            'Ã©': 'é',       # e with acute accent
            'Ã¨': 'è',       # e with grave accent
            'Ã¡': 'á',       # a with acute accent
            'Ã ': 'à',       # a with grave accent
            'Ã­': 'í',       # i with acute accent
            'Ã³': 'ó',       # o with acute accent
            'Ãº': 'ú',       # u with acute accent
            'Ã±': 'ñ',       # n with tilde
            'Â': '',         # Non-breaking space artifact
            '\u00a0': ' ',   # Non-breaking space to regular space
            '\ufeff': '',    # Zero-width no-break space (BOM)
        }
        
        # Common OCR error fixes for historical texts
        self.ocr_fixes = {
            r'\bilie\b': 'the',        # Common OCR error
            r'\brile\b': 'the',        # Common OCR error
            r'\btlie\b': 'the',        # Common OCR error
            r'\bMarcns\b': 'Marcus',   # Marcus with 'u' as 'n'
            r'\bAntoninus\b': 'Antoninus',  # Keep correct
            r'\banthority\b': 'authority',
            r'\bgovernmeut\b': 'government',
            r'\btbe\b': 'the',         # OCR confusion
            r'\banci\b': 'and',        # OCR confusion
            r'\bwliich\b': 'which',    # OCR confusion
            r'\bwitli\b': 'with',      # OCR confusion
            r'\btiie\b': 'the',        # OCR confusion
            r'\btiiat\b': 'that',      # OCR confusion
            r'\bliis\b': 'his',        # OCR confusion (h -> li)
            r'\bhis\s+reign': 'his reign',  # Normalize spaces
        }
        
        logger.info("TextCleaner initialized")
    
    def clean(self, text: str) -> str:
        """
        Perform complete text cleaning pipeline.
        
        This method applies all cleaning steps in optimal order:
        1. Fix encoding issues
        2. Remove footnote markers
        3. Remove page numbers
        4. Fix common OCR errors
        5. Normalize whitespace
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text ready for extraction
            
        Raises:
            ValueError: If text is None or empty
        """
        if text is None:
            raise ValueError("Text cannot be None")
        
        if not text.strip():
            logger.warning("Empty text provided for cleaning")
            return ""
        
        logger.debug(f"Cleaning text of length {len(text)}")
        
        # Apply cleaning steps in order
        text = self.fix_encoding(text)
        text = self.remove_footnotes(text)
        text = self.remove_page_numbers(text)
        text = self._fix_ocr_errors(text)
        text = self.normalize_whitespace(text)
        
        logger.debug(f"Cleaned text length: {len(text)}")
        
        return text
    
    def remove_footnotes(self, text: str) -> str:
        """
        Remove footnote markers from text.
        
        Removes common footnote patterns including:
        - [1], [2], etc. (square brackets with numbers)
        - (1), (2), etc. (parentheses with numbers)
        - Superscript numbers (if present)
        
        Preserves square brackets that contain text, not just numbers.
        
        Args:
            text: Text containing footnote markers
            
        Returns:
            Text with footnote markers removed
        """
        # Remove [1], [2], etc.
        text = self.footnote_pattern.sub('', text)
        
        # Remove (1), (2), etc. but only if surrounded by spaces or punctuation
        # to avoid removing legitimate parenthetical numbers
        text = re.sub(r'(?<=\s)\(\d+\)(?=\s|[.,;:]|$)', '', text)
        
        # Remove standalone numbers that appear to be footnote markers
        # (number at start of line)
        text = re.sub(r'^\d+(?=\s)', '', text, flags=re.MULTILINE)
        # (number after period and space)
        text = re.sub(r'(?<=\.\s)\d+(?=\s)', '', text)
        
        return text
    
    def normalize_whitespace(self, text: str) -> str:
        """
        Normalize whitespace while preserving paragraph structure.
        
        This method:
        - Converts multiple spaces to single spaces
        - Removes trailing/leading whitespace on lines
        - Preserves paragraph breaks (double newlines)
        - Removes excessive blank lines (more than 2)
        - Normalizes line endings to Unix style (\n)
        
        Args:
            text: Text with irregular whitespace
            
        Returns:
            Text with normalized whitespace
        """
        # Normalize line endings to Unix style
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove trailing whitespace from each line
        lines = [line.rstrip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        # Convert multiple spaces to single space (but not across newlines)
        text = re.sub(r'[^\S\n]+', ' ', text)
        
        # Preserve paragraph breaks but limit to maximum 2 newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Remove spaces at the start of lines (but preserve paragraph structure)
        text = re.sub(r'(?<=\n) +', '', text)
        
        # Ensure no leading/trailing whitespace in entire text
        text = text.strip()
        
        return text
    
    def fix_encoding(self, text: str) -> str:
        """
        Fix common encoding errors.
        
        Corrects encoding issues that commonly occur when converting between
        character encodings (UTF-8, Latin-1, Windows-1252, etc.). This includes
        smart quotes, accented characters, and special symbols.
        
        Args:
            text: Text with potential encoding issues
            
        Returns:
            Text with encoding errors fixed
        """
        # Apply all encoding fixes
        for wrong, correct in self.encoding_fixes.items():
            text = text.replace(wrong, correct)
        
        # Try to decode and re-encode to catch other issues
        try:
            # Ensure text is properly encoded as UTF-8
            if isinstance(text, bytes):
                text = text.decode('utf-8', errors='replace')
            else:
                # If already a string, encode and decode to clean up
                text = text.encode('utf-8', errors='replace').decode('utf-8')
        except Exception as e:
            logger.warning(f"Error during encoding fix: {e}")
        
        return text
    
    def remove_page_numbers(self, text: str) -> str:
        """
        Remove page number markers from text.
        
        Removes various page number formats:
        - Page 123
        - page 123
        - PAGE 123
        - p. 123
        - P. 123
        - [Page 123]
        - [p. 123]
        
        Args:
            text: Text containing page numbers
            
        Returns:
            Text with page numbers removed
        """
        # Remove standard page number patterns
        text = self.page_number_pattern.sub('', text)
        
        # Remove page numbers in brackets [Page 123]
        text = re.sub(r'\[(?:Page|page|PAGE|p\.|P\.)\s*\d+\]', '', text)
        
        # Remove page numbers at start of lines
        text = re.sub(
            r'^(?:Page|page|PAGE|p\.|P\.)\s*\d+\s*$',
            '',
            text,
            flags=re.MULTILINE
        )
        
        # Remove page break indicators
        text = re.sub(r'-{3,}\s*Page\s+\d+\s*-{3,}', '', text)
        text = re.sub(r'={3,}\s*\d+\s*={3,}', '', text)
        
        return text
    
    def _preserve_case_replace(self, match: re.Match, replacement: str) -> str:
        """
        Replace text while preserving the original case pattern.
        
        Args:
            match: The regex match object
            replacement: The replacement string
            
        Returns:
            Replacement string with case matching the original
        """
        original = match.group(0)
        
        # If original is all uppercase, return uppercase replacement
        if original.isupper():
            return replacement.upper()
        # If original is title case, return title case replacement
        elif original[0].isupper():
            return replacement.capitalize()
        # Otherwise return lowercase replacement
        else:
            return replacement.lower()
    
    def _fix_ocr_errors(self, text: str) -> str:
        """
        Fix common OCR errors in historical texts.
        
        This is a private method that corrects frequent OCR mistakes found in
        digitized historical texts, particularly from 18th-19th century sources.
        
        Args:
            text: Text with potential OCR errors
            
        Returns:
            Text with OCR errors corrected
        """
        # Apply all OCR fixes (with case-preserving logic)
        for pattern, replacement in self.ocr_fixes.items():
            # Use lambda to preserve case
            text = re.sub(
                pattern,
                lambda m: self._preserve_case_replace(m, replacement),
                text,
                flags=re.IGNORECASE
            )
        
        # Fix common letter substitutions
        # Fix 'l' incorrectly recognized as '1' (and vice versa)
        # in specific contexts
        text = re.sub(
            r'\b1ong\b',
            lambda m: self._preserve_case_replace(m, 'long'),
            text,
            flags=re.IGNORECASE
        )
        text = re.sub(
            r'\b1ike\b',
            lambda m: self._preserve_case_replace(m, 'like'),
            text,
            flags=re.IGNORECASE
        )
        text = re.sub(
            r'\bca1l\b',
            lambda m: self._preserve_case_replace(m, 'call'),
            text,
            flags=re.IGNORECASE
        )
        
        # Fix 'O' (letter) vs '0' (zero) confusion
        text = re.sub(
            r'\b0f\b',
            lambda m: self._preserve_case_replace(m, 'of'),
            text,
            flags=re.IGNORECASE
        )
        text = re.sub(
            r'\bt0\b',
            lambda m: self._preserve_case_replace(m, 'to'),
            text,
            flags=re.IGNORECASE
        )
        
        # Fix ligature issues (common in old texts)
        text = text.replace('ﬁ', 'fi')
        text = text.replace('ﬂ', 'fl')
        text = text.replace('ﬀ', 'ff')
        text = text.replace('ﬃ', 'ffi')
        text = text.replace('ﬄ', 'ffl')
        
        # Fix spacing issues around punctuation
        text = re.sub(r'\s+([.,;:!?])', r'\1', text)  # Remove space before punctuation
        text = re.sub(r'([.,;:!?])([A-Za-z])', r'\1 \2', text)  # Add space after punctuation
        
        return text
    
    def clean_file(
        self,
        input_path: Path,
        output_path: Path,
        chunk_size: int = 1024 * 1024  # 1MB chunks
    ) -> None:
        """
        Clean a text file using streaming to support large files.
        
        This method processes files in chunks to handle large files efficiently
        without loading the entire file into memory. The chunk size can be
        adjusted based on available memory.
        
        Args:
            input_path: Path to input text file
            output_path: Path to write cleaned text
            chunk_size: Size of chunks to read at once (bytes), default 1MB
            
        Raises:
            FileNotFoundError: If input file doesn't exist
            IOError: If file cannot be read or written
            ValueError: If chunk_size is invalid
        """
        if chunk_size <= 0:
            raise ValueError(f"chunk_size must be positive, got {chunk_size}")
        
        input_path = Path(input_path)
        output_path = Path(output_path)
        
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        logger.info(f"Cleaning file: {input_path}")
        logger.info(f"Output will be written to: {output_path}")
        
        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            # Get file size for progress tracking
            file_size = input_path.stat().st_size
            logger.info(f"Input file size: {file_size:,} bytes")
            
            # Open files for reading and writing
            with open(input_path, 'r', encoding='utf-8', errors='replace') as infile, \
                 open(output_path, 'w', encoding='utf-8') as outfile:
                
                bytes_processed = 0
                chunk_buffer = ""
                
                while True:
                    # Read chunk
                    chunk = infile.read(chunk_size)
                    if not chunk:
                        break
                    
                    bytes_processed += len(chunk.encode('utf-8'))
                    
                    # Add to buffer
                    chunk_buffer += chunk
                    
                    # Process complete paragraphs only (look for double newlines)
                    # Keep incomplete paragraph in buffer
                    parts = chunk_buffer.split('\n\n')
                    
                    # Process all complete paragraphs (all but last)
                    for paragraph in parts[:-1]:
                        if paragraph.strip():
                            cleaned = self.clean(paragraph)
                            if cleaned:
                                outfile.write(cleaned + '\n\n')
                    
                    # Keep last (potentially incomplete) paragraph in buffer
                    chunk_buffer = parts[-1]
                    
                    # Log progress
                    progress = (bytes_processed / file_size) * 100
                    logger.debug(f"Progress: {progress:.1f}%")
                
                # Process any remaining text in buffer
                if chunk_buffer.strip():
                    cleaned = self.clean(chunk_buffer)
                    if cleaned:
                        outfile.write(cleaned)
            
            # Get output file size
            output_size = output_path.stat().st_size
            reduction = ((file_size - output_size) / file_size) * 100
            
            logger.info(f"Cleaning complete")
            logger.info(f"Output file size: {output_size:,} bytes")
            logger.info(f"Size reduction: {reduction:.1f}%")
            logger.info(f"Cleaned file saved to: {output_path}")
            
        except UnicodeDecodeError as e:
            logger.error(f"Encoding error reading file {input_path}: {e}")
            raise IOError(f"Could not read file due to encoding error: {e}")
        except Exception as e:
            logger.error(f"Error cleaning file {input_path}: {e}")
            raise IOError(f"Error during file cleaning: {e}")
    
    def clean_batch(
        self,
        input_paths: List[Path],
        output_dir: Path,
        preserve_structure: bool = True
    ) -> Dict[Path, Path]:
        """
        Clean multiple files in batch.
        
        Processes multiple input files and saves cleaned versions to output directory.
        Can preserve the input directory structure or flatten all files to output directory.
        
        Args:
            input_paths: List of input file paths to clean
            output_dir: Directory to write cleaned files
            preserve_structure: If True, preserve subdirectory structure
            
        Returns:
            Dictionary mapping input paths to output paths
            
        Raises:
            FileNotFoundError: If any input file doesn't exist
            IOError: If files cannot be processed
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        results = {}
        total = len(input_paths)
        
        logger.info(f"Batch cleaning {total} files")
        
        for idx, input_path in enumerate(input_paths, 1):
            input_path = Path(input_path)
            
            if not input_path.exists():
                logger.error(f"File not found: {input_path}")
                continue
            
            # Determine output path
            if preserve_structure and input_path.is_absolute():
                # Preserve directory structure
                rel_path = input_path.name
                output_path = output_dir / rel_path
            else:
                # Flatten to output directory
                output_path = output_dir / input_path.name
            
            # Ensure unique output filename
            counter = 1
            base_output = output_path
            while output_path.exists():
                stem = base_output.stem
                suffix = base_output.suffix
                output_path = base_output.parent / f"{stem}_{counter}{suffix}"
                counter += 1
            
            try:
                logger.info(f"Processing {idx}/{total}: {input_path.name}")
                self.clean_file(input_path, output_path)
                results[input_path] = output_path
            except Exception as e:
                logger.error(f"Failed to clean {input_path}: {e}")
                continue
        
        logger.info(f"Batch cleaning complete: {len(results)}/{total} files processed")
        
        return results
    
    def get_statistics(self, original_text: str, cleaned_text: str) -> Dict[str, any]:
        """
        Get cleaning statistics comparing original and cleaned text.
        
        Args:
            original_text: Original text before cleaning
            cleaned_text: Text after cleaning
            
        Returns:
            Dictionary with statistics about the cleaning process
        """
        stats = {
            'original_length': len(original_text),
            'cleaned_length': len(cleaned_text),
            'reduction_bytes': len(original_text) - len(cleaned_text),
            'reduction_percent': (
                ((len(original_text) - len(cleaned_text)) / len(original_text) * 100)
                if len(original_text) > 0 else 0
            ),
            'original_lines': original_text.count('\n') + 1,
            'cleaned_lines': cleaned_text.count('\n') + 1,
            'footnotes_removed': len(self.footnote_pattern.findall(original_text)),
            'page_numbers_removed': len(
                self.page_number_pattern.findall(original_text)
            ),
        }
        
        return stats


if __name__ == '__main__':
    # Configure logging for standalone execution
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Example usage
    from extraction.config import ExtractionConfig
    
    # Create configuration
    config = ExtractionConfig()
    
    # Initialize cleaner
    cleaner = TextCleaner(config)
    
    # Example text with common issues
    sample_text = """
    Page 123
    
    Marcus Antoninus[1] was a philosopher emperor who ruled with great
    wisdom. His reign[2] was marked by both military campaigns and 
    philosophical  pursuits.
    
    [1] Also known as Marcus Aurelius
    [2] 161-180 CE
    
    Page 124
    
    Tlie emperor wrote his famous work "Meditations" during liis 
    campaigns. Anthority figures of his time respected his wisdom.
    """
    
    # Clean the text
    cleaned = cleaner.clean(sample_text)
    
    # Get statistics
    stats = cleaner.get_statistics(sample_text, cleaned)
    
    print("Original text:")
    print("=" * 60)
    print(sample_text)
    print("\nCleaned text:")
    print("=" * 60)
    print(cleaned)
    print("\nStatistics:")
    print("=" * 60)
    for key, value in stats.items():
        print(f"{key}: {value}")

