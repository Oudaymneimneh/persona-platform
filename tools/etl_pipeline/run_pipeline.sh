#!/bin/bash
# ETL Pipeline Runner
# Runs all 6 steps in sequence

set -e  # Exit on error

echo "=============================================================================="
echo "                    ETL PIPELINE FOR MARCUS COGNITIVE AI"
echo "=============================================================================="
echo ""
echo "This will:"
echo "  1. Download public domain Stoic texts (legal)"
echo "  2. Extract text from files"
echo "  3. Clean and normalize text"
echo "  4. Detect book/passage structure"
echo "  5. Extract metadata (themes, keywords)"
echo "  6. Remove duplicates"
echo ""
echo "Starting in 3 seconds..."
sleep 3

cd "$(dirname "$0")"

echo ""
echo "=============================================================================="
echo "STEP 1/6: COLLECTION"
echo "=============================================================================="
python3 1_collector.py

echo ""
echo "=============================================================================="
echo "STEP 2/6: EXTRACTION"
echo "=============================================================================="
python3 2_extractor.py

echo ""
echo "=============================================================================="
echo "STEP 3/6: CLEANING"
echo "=============================================================================="
python3 3_cleaner.py

echo ""
echo "=============================================================================="
echo "STEP 4/6: STRUCTURING"
echo "=============================================================================="
python3 4_structurer.py

echo ""
echo "=============================================================================="
echo "STEP 5/6: METADATA EXTRACTION"
echo "=============================================================================="
python3 5_metadata.py

echo ""
echo "=============================================================================="
echo "STEP 6/6: DEDUPLICATION"
echo "=============================================================================="
python3 6_deduplicator.py

echo ""
echo "=============================================================================="
echo "                         PIPELINE COMPLETE!"
echo "=============================================================================="
echo ""
echo "✓ Final passages saved to: /tmp/marcus-cognitive-ai/data/final/final_passages.json"
echo ""
echo "Next steps:"
echo "  1. Review the output"
echo "  2. Use semantic chunker on the data"
echo "  3. Load into RAG system"
echo ""

