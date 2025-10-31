#!/usr/bin/env python
"""
End-to-End Integration Test

Tests the full pipeline: document upload → extraction → results retrieval.
"""

import os
import sys
import time
import json
import asyncio
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from supabase import create_client, Client
from extraction.config import ExtractionConfig
from src.pipeline.orchestrator import PipelineOrchestrator

# Test configuration
TEST_TEXT = """
Marcus Aurelius was Roman Emperor from 161 to 180 CE and a Stoic philosopher.
He is best known for his Meditations, a series of personal writings on Stoic 
philosophy and practical ethics. His reign was marked by military conflicts,
including wars with Parthia and Germania, and by the Antonine Plague.

Despite these challenges, Marcus Aurelius remained committed to his philosophical
principles. The Stoic philosophy emphasized virtue, wisdom, and living in accordance
with nature. Marcus Aurelius applied these principles to his role as emperor,
striving to rule justly and with compassion.

His writings continue to influence modern philosophy and self-help literature.
The Meditations have been translated into many languages and remain widely read today.
"""

def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

async def main():
    print_section("Marcus AI Integration Test")
    
    # Step 1: Check environment
    print("\n1. Checking environment...")
    
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_ANON_KEY")
    
    if not supabase_url or not supabase_key:
        print("❌ SUPABASE_URL or SUPABASE_SERVICE_KEY not set")
        print("   Run ./scripts/setup_supabase.sh first")
        sys.exit(1)
    
    print(f"✓ Supabase URL: {supabase_url}")
    print(f"✓ Supabase Key: {supabase_key[:20]}...")
    
    # Step 2: Connect to Supabase
    print("\n2. Connecting to Supabase...")
    
    try:
        supabase: Client = create_client(supabase_url, supabase_key)
        print("✓ Connected to Supabase")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        sys.exit(1)
    
    # Step 3: Create test document
    print("\n3. Creating test document...")
    
    try:
        doc_data = {
            "user_id": "00000000-0000-0000-0000-000000000000",  # Test user
            "title": "Test: Marcus Aurelius Passage",
            "source_type": "text",
            "content_preview": TEST_TEXT[:500],
            "content_length": len(TEST_TEXT),
            "metadata": {"test": True}
        }
        
        response = supabase.table("documents").insert(doc_data).execute()
        document_id = response.data[0]["id"]
        print(f"✓ Document created: {document_id}")
    except Exception as e:
        print(f"❌ Failed to create document: {e}")
        sys.exit(1)
    
    # Step 4: Create job
    print("\n4. Creating pipeline job...")
    
    try:
        job_data = {
            "user_id": "00000000-0000-0000-0000-000000000000",
            "document_id": document_id,
            "status": "pending",
            "config": {
                "semantic_similarity_threshold": 0.75,
                "chunk_size": 512,
                "chunk_overlap": 50
            },
            "progress_percent": 0
        }
        
        response = supabase.table("jobs").insert(job_data).execute()
        job_id = response.data[0]["id"]
        print(f"✓ Job created: {job_id}")
    except Exception as e:
        print(f"❌ Failed to create job: {e}")
        sys.exit(1)
    
    # Step 5: Run pipeline
    print("\n5. Running extraction pipeline...")
    print("   This may take 30-60 seconds (downloading models on first run)...")
    
    try:
        config = ExtractionConfig()
        orchestrator = PipelineOrchestrator(
            config=config,
            user_id="00000000-0000-0000-0000-000000000000",
            job_id=job_id,
            document_id=document_id,
            enable_llm=False,  # Disable LLM for faster testing
            supabase_client=supabase
        )
        
        results = await orchestrator.run(TEST_TEXT, query="Marcus Aurelius philosophy")
        
        print("\n✓ Pipeline completed!")
        print(f"\nStage Results:")
        for stage, data in results["stages"].items():
            print(f"  {stage}: {data}")
        
        print(f"\nFinal chunks: {len(results['final_chunks'])}")
        
    except Exception as e:
        print(f"❌ Pipeline failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Step 6: Verify results in Supabase
    print("\n6. Verifying results in Supabase...")
    
    try:
        # Check job status
        job_response = supabase.table("jobs").select("*").eq("id", job_id).execute()
        job = job_response.data[0]
        
        print(f"✓ Job status: {job['status']}")
        print(f"  Progress: {job['progress_percent']}%")
        print(f"  Duration: {job.get('duration_ms', 0) / 1000:.2f}s")
        
        # Check chunks
        chunks_response = supabase.table("chunks").select("*").eq("job_id", job_id).execute()
        chunks = chunks_response.data
        
        print(f"✓ Chunks in database: {len(chunks)}")
        
        if chunks:
            print(f"\nTop 3 chunks by score:")
            sorted_chunks = sorted(chunks, key=lambda c: c.get('final_score', 0), reverse=True)
            for i, chunk in enumerate(sorted_chunks[:3], 1):
                score = chunk.get('final_score', 0)
                text_preview = chunk['text'][:80] + "..." if len(chunk['text']) > 80 else chunk['text']
                print(f"\n  {i}. Score: {score:.3f}")
                print(f"     Text: {text_preview}")
                print(f"     Extractor: {chunk.get('extractor_type', 'unknown')}")
        
        # Check metrics
        metrics_response = supabase.table("metrics").select("*").eq("job_id", job_id).execute()
        metrics = metrics_response.data
        
        print(f"\n✓ Metrics recorded: {len(metrics)}")
        for metric in metrics:
            print(f"  {metric['metric_type']}.{metric['metric_name']}: {metric['metric_value']} {metric.get('metric_unit', '')}")
        
    except Exception as e:
        print(f"❌ Failed to verify results: {e}")
        sys.exit(1)
    
    # Step 7: Test GraphQL query (if backend is running)
    print("\n7. Testing GraphQL endpoint (optional)...")
    
    graphql_url = os.getenv("NEXT_PUBLIC_GRAPHQL_URL", "http://localhost:8000/graphql")
    
    try:
        import httpx
        
        query = """
        query TestQuery($jobId: UUID!) {
          job(id: $jobId) {
            id
            status
            progressPercent
            chunkCount
          }
        }
        """
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                graphql_url,
                json={"query": query, "variables": {"jobId": job_id}},
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                if "errors" not in data:
                    print(f"✓ GraphQL query successful")
                    print(f"  Response: {json.dumps(data['data'], indent=2)}")
                else:
                    print(f"⚠ GraphQL returned errors: {data['errors']}")
            else:
                print(f"⚠ GraphQL endpoint not available (status {response.status_code})")
                print(f"  Start backend: python src/api/graphql_app.py")
    
    except Exception as e:
        print(f"⚠ GraphQL test skipped: {e}")
        print(f"  (Backend may not be running)")
    
    # Success!
    print_section("Integration Test Complete ✓")
    
    print("\nSummary:")
    print(f"  Document ID: {document_id}")
    print(f"  Job ID: {job_id}")
    print(f"  Chunks extracted: {len(chunks)}")
    print(f"  Status: {job['status']}")
    
    print("\nNext steps:")
    print("  1. Deploy backend: ./scripts/deploy_backend.sh")
    print("  2. Setup frontend: ./scripts/setup_frontend.sh")
    print("  3. Open Replit dashboard to see live metrics")
    
    print("\nView results in Supabase:")
    print(f"  {supabase_url}/project/_/editor")
    
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

