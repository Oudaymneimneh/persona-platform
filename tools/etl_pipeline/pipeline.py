"""
Complete ETL Pipeline Orchestrator

Runs all 6 steps in sequence with error handling and monitoring.

Mental models:
- Fail-Fast: Stop on critical errors
- Idempotence: Can rerun safely
- Observability: Log everything
- Checkpoints: Save state at each step
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
import json

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import all steps
from importlib import import_module

# Dynamic imports to handle numbered files
collector_module = import_module('1_collector')
extractor_module = import_module('2_extractor')
cleaner_module = import_module('3_cleaner')
structurer_module = import_module('4_structurer')
metadata_module = import_module('5_metadata')
deduplicator_module = import_module('6_deduplicator')

PublicDomainCollector = collector_module.PublicDomainCollector
TextExtractor = extractor_module.TextExtractor
TextCleaner = cleaner_module.TextCleaner
StructureDetector = structurer_module.StructureDetector
MetadataExtractor = metadata_module.MetadataExtractor
Deduplicator = deduplicator_module.Deduplicator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('/tmp/marcus-cognitive-ai/etl_pipeline.log')
    ]
)

logger = logging.getLogger(__name__)


class ETLPipeline:
    """
    Complete ETL pipeline for Stoic texts.
    
    Steps:
    1. Collection - Download public domain sources
    2. Extraction - Extract text from files
    3. Cleaning - Remove noise, normalize
    4. Structuring - Detect hierarchy
    5. Metadata - Extract themes, keywords
    6. Deduplication - Remove duplicates
    """
    
    def __init__(self, base_dir: str = "/tmp/marcus-cognitive-ai/data"):
        """
        Initialize pipeline.
        
        Args:
            base_dir: Base directory for all data
        """
        self.base_dir = Path(base_dir)
        
        # Create directory structure
        self.dirs = {
            'raw': self.base_dir / 'raw',
            'extracted': self.base_dir / 'extracted',
            'cleaned': self.base_dir / 'cleaned',
            'structured': self.base_dir / 'structured',
            'enriched': self.base_dir / 'enriched',
            'final': self.base_dir / 'final'
        }
        
        for dir_path in self.dirs.values():
            dir_path.mkdir(parents=True, exist_ok=True)
        
        logger.info("=" * 80)
        logger.info("ETL PIPELINE INITIALIZED")
        logger.info("=" * 80)
        logger.info(f"Base directory: {self.base_dir}")
        
    def run_step(self, step_num: int, step_name: str, step_func):
        """
        Run a single pipeline step with error handling.
        
        Args:
            step_num: Step number (1-6)
            step_name: Human-readable name
            step_func: Function to execute
            
        Returns:
            Result from step_func or None if failed
        """
        logger.info("\n" + "=" * 80)
        logger.info(f"STEP {step_num}/6: {step_name.upper()}")
        logger.info("=" * 80)
        
        start_time = datetime.now()
        
        try:
            result = step_func()
            
            duration = (datetime.now() - start_time).total_seconds()
            logger.info(f"✓ {step_name} completed in {duration:.1f}s")
            
            return result
            
        except Exception as e:
            logger.error(f"✗ {step_name} failed: {e}", exc_info=True)
            raise
    
    def step1_collection(self):
        """Step 1: Download public domain texts."""
        collector = PublicDomainCollector(output_dir=str(self.dirs['raw']))
        results = collector.download_all()
        return results
    
    def step2_extraction(self):
        """Step 2: Extract text from files."""
        extractor = TextExtractor(
            input_dir=str(self.dirs['raw']),
            output_dir=str(self.dirs['extracted'])
        )
        results = extractor.extract_all()
        return results
    
    def step3_cleaning(self):
        """Step 3: Clean and normalize text."""
        cleaner = TextCleaner(
            input_dir=str(self.dirs['extracted']),
            output_dir=str(self.dirs['cleaned'])
        )
        results = cleaner.clean_all()
        return results
    
    def step4_structuring(self):
        """Step 4: Detect hierarchical structure."""
        structurer = StructureDetector(
            input_dir=str(self.dirs['cleaned']),
            output_dir=str(self.dirs['structured'])
        )
        summary = structurer.structure_all()
        return summary
    
    def step5_metadata(self):
        """Step 5: Extract metadata."""
        metadata_extractor = MetadataExtractor(
            input_dir=str(self.dirs['structured']),
            output_dir=str(self.dirs['enriched'])
        )
        passages = metadata_extractor.extract_all()
        return passages
    
    def step6_deduplication(self):
        """Step 6: Remove duplicates."""
        deduplicator = Deduplicator(
            input_dir=str(self.dirs['enriched']),
            output_dir=str(self.dirs['final']),
            similarity_threshold=0.85
        )
        passages = deduplicator.deduplicate_all()
        return passages
    
    def run_full_pipeline(self):
        """Run complete pipeline."""
        logger.info("\n")
        logger.info("╔" + "=" * 78 + "╗")
        logger.info("║" + " " * 20 + "ETL PIPELINE STARTING" + " " * 37 + "║")
        logger.info("╚" + "=" * 78 + "╝")
        logger.info("\n")
        
        start_time = datetime.now()
        
        try:
            # Run all steps
            self.run_step(1, "Collection", self.step1_collection)
            self.run_step(2, "Extraction", self.step2_extraction)
            self.run_step(3, "Cleaning", self.step3_cleaning)
            self.run_step(4, "Structuring", self.step4_structuring)
            self.run_step(5, "Metadata Extraction", self.step5_metadata)
            final_passages = self.run_step(6, "Deduplication", self.step6_deduplication)
            
            # Calculate total time
            total_time = (datetime.now() - start_time).total_seconds()
            
            # Generate summary
            self.generate_summary(final_passages, total_time)
            
            logger.info("\n")
            logger.info("╔" + "=" * 78 + "╗")
            logger.info("║" + " " * 20 + "ETL PIPELINE COMPLETE!" + " " * 36 + "║")
            logger.info("╚" + "=" * 78 + "╝")
            logger.info("\n")
            
            return final_passages
            
        except Exception as e:
            logger.error("\n" + "=" * 80)
            logger.error("PIPELINE FAILED")
            logger.error("=" * 80)
            logger.error(f"Error: {e}")
            logger.error("Check logs for details")
            raise
    
    def generate_summary(self, final_passages: list, total_time: float):
        """Generate and save pipeline summary."""
        summary = {
            'timestamp': datetime.now().isoformat(),
            'total_time_seconds': total_time,
            'total_passages': len(final_passages),
            'total_characters': sum(p.get('char_count', 0) for p in final_passages),
            'sources': list(set(p.get('source', 'unknown') for p in final_passages)),
            'avg_passage_length': sum(p.get('char_count', 0) for p in final_passages) / len(final_passages) if final_passages else 0,
            'steps_completed': 6,
            'output_file': str(self.dirs['final'] / 'final_passages.json')
        }
        
        # Save summary
        summary_file = self.dirs['final'] / 'pipeline_summary.json'
        summary_file.write_text(json.dumps(summary, indent=2))
        
        logger.info("\n" + "=" * 80)
        logger.info("PIPELINE SUMMARY")
        logger.info("=" * 80)
        logger.info(f"Total time: {total_time:.1f}s ({total_time/60:.1f} minutes)")
        logger.info(f"Final passages: {summary['total_passages']}")
        logger.info(f"Total characters: {summary['total_characters']:,}")
        logger.info(f"Average passage length: {summary['avg_passage_length']:.0f} chars")
        logger.info(f"\nSources processed:")
        for source in summary['sources']:
            count = sum(1 for p in final_passages if p.get('source') == source)
            logger.info(f"  • {source}: {count} passages")
        logger.info(f"\nOutput saved to:")
        logger.info(f"  {summary['output_file']}")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='ETL Pipeline for Marcus Aurelius Cognitive AI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run full pipeline
  python pipeline.py
  
  # Run specific steps
  python 1_collector.py
  python 2_extractor.py
  # etc.
        """
    )
    
    parser.add_argument(
        '--base-dir',
        default='/tmp/marcus-cognitive-ai/data',
        help='Base directory for data (default: /tmp/marcus-cognitive-ai/data)'
    )
    
    args = parser.parse_args()
    
    # Run pipeline
    pipeline = ETLPipeline(base_dir=args.base_dir)
    pipeline.run_full_pipeline()
    
    print("\n✓ ETL Pipeline complete!")
    print(f"✓ Final data ready at: {pipeline.dirs['final']}")
    print("\nNext steps:")
    print("  1. Review the final passages: data/final/final_passages.json")
    print("  2. Use with semantic chunker: python tools/semantic_chunker.py")
    print("  3. Load into RAG system: python cognitive_system.py")


if __name__ == "__main__":
    main()

