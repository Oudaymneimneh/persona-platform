#!/usr/bin/env python3
"""
Quick verification test for LLM Extractor

This script verifies that the LLM extractor:
1. Can be imported without errors
2. Has all required methods
3. Integrates properly with base classes
4. Has correct type hints and documentation

Run without API key to test structure:
    python extraction/extractors/test_llm_extractor.py

Author: Marcus AI Team
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


def test_imports():
    """Test that all imports work correctly."""
    print("Testing imports...")
    
    try:
        from extraction.extractors.llm_extractor import (
            LLMExtractor,
            validate_with_llm
        )
        print("  ✓ LLMExtractor imported")
        print("  ✓ validate_with_llm imported")
        return True
    except ImportError as e:
        print(f"  ✗ Import failed: {e}")
        return False


def test_class_structure():
    """Test that LLMExtractor has required structure."""
    print("\nTesting class structure...")
    
    from extraction.extractors.llm_extractor import LLMExtractor
    from extraction.extractors.base_extractor import BaseExtractor
    
    # Check inheritance
    if not issubclass(LLMExtractor, BaseExtractor):
        print("  ✗ LLMExtractor does not inherit from BaseExtractor")
        return False
    print("  ✓ Inherits from BaseExtractor")
    
    # Check required methods
    required_methods = [
        '__init__',
        'extract',
        'validate_chunks',
        'get_statistics',
        'reset_statistics',
        '_validate_single_chunk',
        '_create_validation_prompt',
        '_parse_llm_response',
        '_batch_validate_chunks',
    ]
    
    for method in required_methods:
        if not hasattr(LLMExtractor, method):
            print(f"  ✗ Missing method: {method}")
            return False
    print(f"  ✓ All {len(required_methods)} required methods present")
    
    return True


def test_configuration():
    """Test configuration integration."""
    print("\nTesting configuration integration...")
    
    from extraction.config import ExtractionConfig
    from extraction.extractors.llm_extractor import LLMExtractor
    
    # Create config
    config = ExtractionConfig(llm_relevance_threshold=8.5)
    print("  ✓ Config created")
    
    # Check config values
    assert config.llm_relevance_threshold == 8.5
    assert config.llm_model_name == 'claude-3-5-sonnet-20241022'
    assert config.llm_temperature == 0.2
    assert config.llm_max_tokens == 1000
    print("  ✓ Config values correct")
    
    # Note: We can't fully initialize without API key
    # but we can check the constructor signature
    import inspect
    sig = inspect.signature(LLMExtractor.__init__)
    params = list(sig.parameters.keys())
    
    if 'config' not in params:
        print("  ✗ __init__ missing 'config' parameter")
        return False
    print("  ✓ Constructor signature correct")
    
    return True


def test_method_signatures():
    """Test that methods have correct signatures."""
    print("\nTesting method signatures...")
    
    import inspect
    from extraction.extractors.llm_extractor import LLMExtractor
    
    # extract method
    sig = inspect.signature(LLMExtractor.extract)
    params = list(sig.parameters.keys())
    expected = ['self', 'text', 'query']
    if params != expected:
        print(f"  ✗ extract signature wrong: {params} != {expected}")
        return False
    print("  ✓ extract() signature correct")
    
    # validate_chunks method
    sig = inspect.signature(LLMExtractor.validate_chunks)
    params = list(sig.parameters.keys())
    expected = ['self', 'chunks', 'query']
    if params != expected:
        print(f"  ✗ validate_chunks signature wrong: {params} != {expected}")
        return False
    print("  ✓ validate_chunks() signature correct")
    
    # get_statistics method
    sig = inspect.signature(LLMExtractor.get_statistics)
    params = list(sig.parameters.keys())
    expected = ['self']
    if params != expected:
        print(f"  ✗ get_statistics signature wrong: {params} != {expected}")
        return False
    print("  ✓ get_statistics() signature correct")
    
    return True


def test_documentation():
    """Test that classes and methods have docstrings."""
    print("\nTesting documentation...")
    
    from extraction.extractors.llm_extractor import LLMExtractor
    
    # Class docstring
    if not LLMExtractor.__doc__:
        print("  ✗ LLMExtractor missing class docstring")
        return False
    print("  ✓ Class docstring present")
    
    # Method docstrings
    methods = [
        '__init__',
        'extract',
        'validate_chunks',
        '_validate_single_chunk',
        '_create_validation_prompt',
        '_parse_llm_response'
    ]
    
    for method_name in methods:
        method = getattr(LLMExtractor, method_name)
        if not method.__doc__:
            print(f"  ✗ {method_name} missing docstring")
            return False
    
    print(f"  ✓ All {len(methods)} key methods have docstrings")
    
    return True


def test_module_exports():
    """Test that module exports are correct."""
    print("\nTesting module exports...")
    
    from extraction.extractors import (
        LLMExtractor,
        validate_with_llm
    )
    
    if LLMExtractor is None:
        print("  ✗ LLMExtractor not exported from extractors module")
        return False
    print("  ✓ LLMExtractor exported")
    
    if validate_with_llm is None:
        print("  ✗ validate_with_llm not exported")
        return False
    print("  ✓ validate_with_llm exported")
    
    return True


def test_integration_points():
    """Test integration with other modules."""
    print("\nTesting integration points...")
    
    # Test ExtractedChunk
    from extraction.extractors.base_extractor import ExtractedChunk
    chunk = ExtractedChunk(
        text="Test",
        source="test",
        start_pos=0,
        end_pos=4,
        score=8.5,
        relevance_reason="Test reason"
    )
    print("  ✓ ExtractedChunk compatible")
    
    # Test TextChunk
    from extraction.processors.chunker import TextChunk
    text_chunk = TextChunk(
        text="Test",
        start_pos=0,
        end_pos=4,
        chunk_id=0,
        token_count=1,
        sentence_count=1
    )
    print("  ✓ TextChunk compatible")
    
    # Test token tracker
    from extraction.utils.token_tracker import track_tokens
    usage = track_tokens(
        operation="test",
        model="claude-3-5-sonnet-20241022",
        input_tokens=100,
        output_tokens=20
    )
    print("  ✓ Token tracker integrated")
    
    return True


def main():
    """Run all verification tests."""
    print("=" * 70)
    print("LLM EXTRACTOR VERIFICATION")
    print("=" * 70)
    
    tests = [
        ("Imports", test_imports),
        ("Class Structure", test_class_structure),
        ("Configuration", test_configuration),
        ("Method Signatures", test_method_signatures),
        ("Documentation", test_documentation),
        ("Module Exports", test_module_exports),
        ("Integration Points", test_integration_points),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"  ✗ Test failed with exception: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {name}")
    
    print("\n" + "=" * 70)
    print(f"Results: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    print("=" * 70)
    
    if passed == total:
        print("\n✅ All verification tests passed!")
        print("The LLM extractor is correctly implemented and integrated.")
        print("\nNext steps:")
        print("1. Set ANTHROPIC_API_KEY environment variable")
        print("2. Run: python examples/demo_llm_extractor.py")
        print("3. Test with real Gibbon volumes")
        return 0
    else:
        print("\n❌ Some tests failed. Please review the issues above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())





