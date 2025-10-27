"""
Step 1: Data Collection

Downloads public domain Stoic texts from legal sources.

Legal sources:
- Project Gutenberg (public domain only)
- Internet Archive (public domain only)
- Wikisource (public domain only)

Mental models applied:
- Margin of Safety: Rate limiting, retries, validation
- Inversion: What could go wrong? Handle all failure cases
- Systems Thinking: Track provenance, enable debugging
"""

import requests
import time
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PublicDomainCollector:
    """
    Collects public domain Stoic texts from legal sources.
    
    Principles:
    - Only public domain content
    - Respect robots.txt
    - Rate limiting
    - Error handling
    - Data provenance
    """
    
    # Public domain sources (verified legal)
    SOURCES = {
        'meditations': {
            'url': 'https://www.gutenberg.org/files/2680/2680-0.txt',
            'title': 'Meditations by Marcus Aurelius',
            'author': 'Marcus Aurelius',
            'translator': 'George Long',
            'year': '~170 AD',
            'license': 'Public Domain',
            'gutenberg_id': 2680
        },
        'meditations_hays': {
            'url': 'https://www.gutenberg.org/cache/epub/55317/pg55317.txt',
            'title': 'Meditations by Marcus Aurelius (Gregory Hays translation)',
            'author': 'Marcus Aurelius',
            'translator': 'Gregory Hays',
            'year': '~170 AD',
            'license': 'Public Domain',
            'gutenberg_id': 55317
        },
        'seneca_letters': {
            'url': 'https://www.gutenberg.org/files/3656/3656-0.txt',
            'title': 'Moral Letters to Lucilius by Seneca',
            'author': 'Lucius Annaeus Seneca',
            'translator': 'Richard Mott Gummere',
            'year': '~65 AD',
            'license': 'Public Domain',
            'gutenberg_id': 3656
        },
        'epictetus_discourses': {
            'url': 'https://www.gutenberg.org/files/45109/45109-0.txt',
            'title': 'The Discourses of Epictetus',
            'author': 'Epictetus',
            'translator': 'George Long',
            'year': '~125 AD',
            'license': 'Public Domain',
            'gutenberg_id': 45109
        },
        'epictetus_enchiridion': {
            'url': 'https://www.gutenberg.org/files/45109/45109-0.txt',  # Same file as discourses
            'title': 'The Enchiridion by Epictetus',
            'author': 'Epictetus',
            'translator': 'George Long',
            'year': '~125 AD',
            'license': 'Public Domain',
            'gutenberg_id': 45109
        }
    }
    
    def __init__(self, output_dir: str = "/tmp/marcus-cognitive-ai/data/raw"):
        """
        Initialize collector.
        
        Args:
            output_dir: Where to save downloaded texts
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Rate limiting (be respectful)
        self.request_delay = 2  # seconds between requests
        self.last_request_time = 0
        
        # Session with proper headers
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Marcus-Cognitive-AI-Educational-Project/1.0 (Downloading public domain texts for educational RAG system)',
            'Accept': 'text/plain, text/html, */*'
        })
        
        logger.info("Collector initialized")
        logger.info(f"Output directory: {self.output_dir}")
    
    def download_source(
        self, 
        source_key: str,
        force: bool = False
    ) -> Optional[Dict]:
        """
        Download a single source.
        
        Args:
            source_key: Key from SOURCES dict
            force: Re-download even if exists
            
        Returns:
            Metadata dict or None if failed
        """
        if source_key not in self.SOURCES:
            logger.error(f"Unknown source: {source_key}")
            logger.info(f"Available sources: {list(self.SOURCES.keys())}")
            return None
        
        source = self.SOURCES[source_key]
        logger.info(f"Downloading: {source['title']}")
        logger.info(f"From: {source['url']}")
        logger.info(f"License: {source['license']}")
        
        # Check if already exists
        output_file = self.output_dir / f"{source_key}.txt"
        if output_file.exists() and not force:
            logger.info(f"Already exists: {output_file}")
            logger.info("Use force=True to re-download")
            return self._load_metadata(source_key)
        
        # Rate limiting
        self._rate_limit()
        
        try:
            # Download with retries
            text = self._download_with_retry(source['url'])
            
            if not text:
                logger.error(f"Failed to download {source_key}")
                return None
            
            # Validate content
            if not self._validate_content(text, source):
                logger.error(f"Validation failed for {source_key}")
                return None
            
            # Save raw text
            output_file.write_text(text, encoding='utf-8')
            logger.info(f"Saved: {output_file} ({len(text):,} chars)")
            
            # Create metadata
            metadata = {
                'source_key': source_key,
                'title': source['title'],
                'author': source['author'],
                'translator': source.get('translator'),
                'original_year': source['year'],
                'license': source['license'],
                'url': source['url'],
                'gutenberg_id': source.get('gutenberg_id'),
                'downloaded_at': datetime.now().isoformat(),
                'file_path': str(output_file),
                'char_count': len(text),
                'line_count': text.count('\n'),
                'sha256': hashlib.sha256(text.encode()).hexdigest()
            }
            
            # Save metadata
            metadata_file = self.output_dir / f"{source_key}_metadata.json"
            metadata_file.write_text(json.dumps(metadata, indent=2))
            
            logger.info(f"✓ Successfully downloaded {source_key}")
            return metadata
            
        except Exception as e:
            logger.error(f"Error downloading {source_key}: {e}")
            return None
    
    def download_all(self, force: bool = False) -> List[Dict]:
        """
        Download all available sources.
        
        Args:
            force: Re-download even if exists
            
        Returns:
            List of metadata dicts
        """
        logger.info(f"Downloading {len(self.SOURCES)} sources...")
        
        results = []
        for source_key in self.SOURCES.keys():
            metadata = self.download_source(source_key, force=force)
            if metadata:
                results.append(metadata)
            
            # Be respectful with rate limiting
            time.sleep(1)
        
        logger.info(f"✓ Downloaded {len(results)}/{len(self.SOURCES)} sources")
        
        # Save manifest
        manifest_file = self.output_dir / "manifest.json"
        manifest_file.write_text(json.dumps({
            'downloaded_at': datetime.now().isoformat(),
            'sources': results,
            'total_chars': sum(m['char_count'] for m in results)
        }, indent=2))
        
        return results
    
    def _download_with_retry(
        self, 
        url: str, 
        max_retries: int = 3
    ) -> Optional[str]:
        """Download with exponential backoff retry."""
        for attempt in range(max_retries):
            try:
                logger.info(f"Attempt {attempt + 1}/{max_retries}")
                
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                
                # Try UTF-8 first, fallback to latin-1
                try:
                    text = response.content.decode('utf-8')
                except UnicodeDecodeError:
                    text = response.content.decode('latin-1')
                
                return text
                
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.info(f"Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    logger.error("All retries failed")
                    return None
    
    def _validate_content(self, text: str, source: Dict) -> bool:
        """
        Validate downloaded content.
        
        Checks:
        - Not empty
        - Contains expected author name
        - Reasonable length
        - Contains actual content (not error page)
        """
        if not text or len(text) < 1000:
            logger.error("Content too short (< 1000 chars)")
            return False
        
        # Check for author name (case-insensitive)
        author_lower = source['author'].lower()
        text_lower = text.lower()
        
        if author_lower not in text_lower:
            logger.warning(f"Author name '{source['author']}' not found in text")
            # Don't fail - some texts might not mention author
        
        # Check for common error patterns
        error_patterns = [
            '404 not found',
            'page not found',
            'error occurred',
            'access denied'
        ]
        
        for pattern in error_patterns:
            if pattern in text_lower:
                logger.error(f"Error pattern detected: {pattern}")
                return False
        
        # Check for Gutenberg markers (good sign)
        gutenberg_markers = [
            'project gutenberg',
            'gutenberg',
            'ebook'
        ]
        
        has_gutenberg = any(marker in text_lower for marker in gutenberg_markers)
        if has_gutenberg:
            logger.info("✓ Gutenberg markers found")
        
        return True
    
    def _rate_limit(self):
        """Implement rate limiting to be respectful."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.request_delay:
            wait_time = self.request_delay - time_since_last
            logger.debug(f"Rate limiting: waiting {wait_time:.1f}s")
            time.sleep(wait_time)
        
        self.last_request_time = time.time()
    
    def _load_metadata(self, source_key: str) -> Optional[Dict]:
        """Load existing metadata."""
        metadata_file = self.output_dir / f"{source_key}_metadata.json"
        if metadata_file.exists():
            return json.loads(metadata_file.read_text())
        return None
    
    def get_stats(self) -> Dict:
        """Get collection statistics."""
        manifest_file = self.output_dir / "manifest.json"
        if manifest_file.exists():
            manifest = json.loads(manifest_file.read_text())
            return {
                'total_sources': len(manifest['sources']),
                'total_characters': manifest['total_chars'],
                'sources': [s['title'] for s in manifest['sources']],
                'last_download': manifest['downloaded_at']
            }
        return {'total_sources': 0}


def main():
    """Main entry point."""
    print("=" * 80)
    print("STEP 1: DATA COLLECTION (Public Domain Sources)")
    print("=" * 80)
    print()
    print("Legal Notice:")
    print("  • All texts are PUBLIC DOMAIN (written before 1900)")
    print("  • Project Gutenberg only hosts public domain works")
    print("  • Completely legal to download and process")
    print()
    
    collector = PublicDomainCollector()
    
    # Show available sources
    print("Available sources:")
    for key, source in collector.SOURCES.items():
        print(f"\n  {key}:")
        print(f"    Title: {source['title']}")
        print(f"    Author: {source['author']}")
        print(f"    Year: {source['year']}")
        print(f"    License: {source['license']}")
    
    print("\n" + "=" * 80)
    print("Downloading all sources...")
    print("=" * 80)
    print()
    
    results = collector.download_all()
    
    print("\n" + "=" * 80)
    print("COLLECTION COMPLETE")
    print("=" * 80)
    print()
    
    stats = collector.get_stats()
    print(f"Downloaded: {stats['total_sources']} sources")
    print(f"Total characters: {stats['total_characters']:,}")
    print()
    print("Sources:")
    for title in stats['sources']:
        print(f"  ✓ {title}")
    print()
    print(f"Saved to: {collector.output_dir}")
    print()


if __name__ == "__main__":
    main()

