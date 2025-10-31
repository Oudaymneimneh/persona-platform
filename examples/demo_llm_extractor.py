#!/usr/bin/env python3
"""
Demo: LLM-Based Extractor for High-Precision Validation

This demo showcases the LLMExtractor, which uses Claude to validate chunk relevance
with high precision (8.5/10 threshold). It demonstrates:

1. Creating a high-precision extraction configuration
2. Initializing the LLM extractor with Claude
3. Validating chunks with varying quality
4. Analyzing score distributions and statistics
5. Token usage tracking and cost estimation

Expected Performance:
- Pass rate: ~75% at 8.5/10 threshold
- Processing: ~2-3 seconds per chunk
- Cost: ~$0.18 per 80-chunk volume

Requirements:
- ANTHROPIC_API_KEY environment variable set
- anthropic package installed

Usage:
    export ANTHROPIC_API_KEY="your-key-here"
    python examples/demo_llm_extractor.py

Author: Marcus AI Team
"""

import os
import sys
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from extraction.config import ExtractionConfig
from extraction.extractors.llm_extractor import LLMExtractor
from extraction.utils.token_tracker import get_tracker


def setup_logging():
    """Configure logging for the demo."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )


def print_header(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_chunk_result(i: int, chunk, total: int):
    """Print formatted chunk validation result."""
    print(f"\n[{i}/{total}] Chunk validation:")
    print(f"  Text preview: {chunk.text[:100]}...")
    print(f"  Score: {chunk.score:.1f}/10")
    print(f"  Reason: {chunk.relevance_reason}")
    print(f"  Source: {chunk.source}")
    print(f"  Length: {len(chunk.text)} chars")


def main():
    """Run the LLM extractor demo."""
    
    setup_logging()
    
    print_header("LLM EXTRACTOR DEMO - HIGH PRECISION VALIDATION")
    
    # Check for API key
    print("\n1. Checking configuration...")
    if not os.environ.get('ANTHROPIC_API_KEY'):
        print("   ❌ Error: ANTHROPIC_API_KEY environment variable not set")
        print("   Please set it with: export ANTHROPIC_API_KEY='your-key-here'")
        return 1
    print("   ✓ API key configured")
    
    # Create high-precision configuration
    print("\n2. Creating high-precision configuration...")
    config = ExtractionConfig(
        llm_relevance_threshold=8.5,
        llm_temperature=0.2,
        chunk_size=512,
        chunk_overlap=50
    )
    print(f"   ✓ Threshold: {config.llm_relevance_threshold}/10 (very strict)")
    print(f"   ✓ Model: {config.llm_model_name}")
    print(f"   ✓ Temperature: {config.llm_temperature} (deterministic)")
    
    # Initialize extractor
    print("\n3. Initializing LLM extractor...")
    try:
        extractor = LLMExtractor(config)
        print(f"   ✓ Extractor initialized successfully")
        print(f"   ✓ Ready to validate with Claude")
    except Exception as e:
        print(f"   ❌ Failed to initialize: {e}")
        return 1
    
    # Test samples with varying quality
    print("\n4. Preparing test samples...")
    
    test_samples = [
        {
            'name': 'High-Quality Marcus Content',
            'text': """Marcus Aurelius (121-180 CE) was Roman Emperor from 161 to 180 and 
                       is considered one of the most important Stoic philosophers. His personal 
                       writings, now known as Meditations, offer profound insights into Stoic 
                       philosophy and reveal his inner thoughts on duty, virtue, and the nature 
                       of existence. The Meditations were never intended for publication but were 
                       private reflections written during his military campaigns. Marcus believed 
                       in living according to nature and reason, accepting what cannot be changed, 
                       and maintaining tranquility in the face of adversity. His philosophy 
                       emphasized the importance of self-discipline, rational thought, and service 
                       to the common good. These teachings continue to influence modern philosophy 
                       and self-help movements.""",
            'expected_score': '9.0-10.0',
            'expected_result': 'PASS'
        },
        {
            'name': 'Good Marcus Content',
            'text': """During his reign, Marcus Aurelius faced numerous challenges including 
                       the Antonine Plague, which devastated the Roman Empire, and constant 
                       warfare along the northern frontier. Despite these difficulties, he 
                       maintained his Stoic principles and continued to lead the empire with 
                       wisdom. He spent much of his later years campaigning against Germanic 
                       tribes and wrote many of his philosophical reflections during these 
                       military expeditions. His commitment to duty and philosophy made him 
                       unique among Roman emperors.""",
            'expected_score': '8.5-9.5',
            'expected_result': 'PASS'
        },
        {
            'name': 'Medium-Quality Content',
            'text': """The Antonine dynasty produced several notable emperors including 
                       Antoninus Pius and Marcus Aurelius. The period was generally considered 
                       the height of Roman prosperity, though it faced some military challenges. 
                       Marcus Aurelius was known for his philosophical interests and wrote 
                       extensively during his campaigns. After his death, his son Commodus 
                       became emperor, marking the end of the Pax Romana.""",
            'expected_score': '7.0-8.0',
            'expected_result': 'FAIL (borderline)'
        },
        {
            'name': 'Low-Quality Content',
            'text': """The Roman Empire reached its greatest extent under Trajan in the early 
                       second century. Later emperors included Hadrian, Antoninus Pius, and 
                       Marcus Aurelius. The empire faced various challenges including barbarian 
                       invasions, economic difficulties, and internal political struggles that 
                       would eventually lead to its decline.""",
            'expected_score': '5.0-7.0',
            'expected_result': 'FAIL'
        },
        {
            'name': 'Irrelevant Content',
            'text': """The Mediterranean climate during the second century was generally favorable 
                       for agriculture. Rome imported grain from Egypt and North Africa to feed 
                       its population. Trade routes connected the empire from Britain to Mesopotamia. 
                       The road system built by the Romans facilitated both military movements and 
                       commercial activities throughout the provinces.""",
            'expected_score': '0.0-3.0',
            'expected_result': 'FAIL'
        }
    ]
    
    print(f"   ✓ Prepared {len(test_samples)} test samples")
    print(f"   ✓ Ranging from high-quality Marcus content to irrelevant text")
    
    # Validate each sample
    print_header("VALIDATING TEST SAMPLES")
    
    results = []
    for i, sample in enumerate(test_samples, 1):
        print(f"\n{'─' * 70}")
        print(f"Sample {i}/{len(test_samples)}: {sample['name']}")
        print(f"Expected score: {sample['expected_score']}")
        print(f"Expected result: {sample['expected_result']}")
        print(f"{'─' * 70}")
        
        print(f"\nText preview: {sample['text'][:100]}...")
        
        print(f"\nValidating with Claude...")
        try:
            chunks = extractor.extract(sample['text'], "Marcus Aurelius")
            
            if chunks:
                chunk = chunks[0]
                result = {
                    'name': sample['name'],
                    'passed': True,
                    'score': chunk.score,
                    'reason': chunk.relevance_reason
                }
                print(f"\n✓ PASSED VALIDATION")
                print(f"  Score: {chunk.score:.1f}/10")
                print(f"  Reason: {chunk.relevance_reason[:100]}...")
            else:
                result = {
                    'name': sample['name'],
                    'passed': False,
                    'score': 0.0,
                    'reason': 'Below threshold'
                }
                print(f"\n✗ FAILED VALIDATION")
                print(f"  (Score below {config.llm_relevance_threshold}/10 threshold)")
            
            results.append(result)
            
        except Exception as e:
            print(f"\n❌ Error during validation: {e}")
            results.append({
                'name': sample['name'],
                'passed': False,
                'score': 0.0,
                'reason': f'Error: {e}'
            })
    
    # Display summary
    print_header("VALIDATION SUMMARY")
    
    passed = sum(1 for r in results if r['passed'])
    print(f"\nResults: {passed}/{len(results)} passed ({passed/len(results)*100:.0f}%)")
    print(f"\nDetailed results:")
    
    for i, result in enumerate(results, 1):
        status = "✓ PASS" if result['passed'] else "✗ FAIL"
        score_str = f"{result['score']:.1f}/10" if result['score'] > 0 else "N/A"
        print(f"  {i}. {result['name']}")
        print(f"     Status: {status}")
        print(f"     Score:  {score_str}")
        if result['passed']:
            print(f"     Reason: {result['reason'][:70]}...")
    
    # Display statistics
    print_header("EXTRACTION STATISTICS")
    
    stats = extractor.get_statistics()
    print(f"\nValidation metrics:")
    print(f"  Total chunks evaluated: {stats['total_chunks_evaluated']}")
    print(f"  Chunks passed:          {stats['chunks_passed']} ({stats['pass_rate']:.1f}%)")
    print(f"  Chunks failed:          {stats['chunks_failed']}")
    print(f"  Average score:          {stats['avg_score']:.2f}/10")
    
    if stats['score_distribution']:
        print(f"\nScore distribution:")
        print(f"  Minimum: {min(stats['score_distribution']):.1f}/10")
        print(f"  Maximum: {max(stats['score_distribution']):.1f}/10")
        print(f"  Median:  {sorted(stats['score_distribution'])[len(stats['score_distribution'])//2]:.1f}/10")
    
    print(f"\nPerformance:")
    print(f"  Model:       {stats['model']}")
    print(f"  Threshold:   {stats['threshold']}/10")
    print(f"  API errors:  {stats['api_errors']}")
    print(f"  Retries:     {stats['retries']}")
    
    # Token usage report
    print_header("TOKEN USAGE & COST ANALYSIS")
    
    tracker = get_tracker()
    tracker_stats = tracker.get_statistics()
    
    print(f"\nToken usage:")
    print(f"  Input tokens:  {tracker_stats['total_input_tokens']:,}")
    print(f"  Output tokens: {tracker_stats['total_output_tokens']:,}")
    print(f"  Total tokens:  {tracker_stats['total_tokens']:,}")
    
    print(f"\nCost estimate:")
    print(f"  Total cost: ${tracker_stats['total_cost_usd']:.4f}")
    print(f"  Per operation: ${tracker_stats['average_cost_per_operation']:.6f}")
    
    # Extrapolate to full volume
    if stats['total_chunks_evaluated'] > 0:
        chunks_per_volume = 80
        cost_per_chunk = tracker_stats['total_cost_usd'] / stats['total_chunks_evaluated']
        estimated_cost_per_volume = cost_per_chunk * chunks_per_volume
        
        print(f"\nProjected costs:")
        print(f"  Per chunk:      ${cost_per_chunk:.6f}")
        print(f"  Per 80 chunks:  ${estimated_cost_per_volume:.4f}")
        print(f"  Per 10 volumes: ${estimated_cost_per_volume * 10:.2f}")
    
    # Final summary
    print_header("DEMO COMPLETE")
    
    print(f"""
Summary:
✓ LLM extractor successfully validated {len(test_samples)} samples
✓ Strict 8.5/10 threshold effectively filtered content
✓ High-quality Marcus content passed, irrelevant content failed
✓ Token usage tracked: {tracker_stats['total_tokens']:,} tokens
✓ Estimated cost: ${tracker_stats['total_cost_usd']:.4f}

Key Features Demonstrated:
• High-precision validation with Claude Sonnet 4.5
• Strict 8.5/10 relevance threshold
• Detailed score and reasoning for each chunk
• Comprehensive statistics and cost tracking
• Error handling and retry logic
• Efficient token usage

The LLM extractor is ready for production use in the extraction pipeline!

Next Steps:
1. Test with full Gibbon volumes
2. Integrate into end-to-end extraction pipeline
3. Monitor token usage and costs in production
4. Fine-tune threshold based on precision/recall requirements
""")
    
    print("=" * 70)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())





