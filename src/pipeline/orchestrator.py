"""
Pipeline Orchestrator with Supabase Integration

Coordinates the full extraction pipeline: ingestion → chunking → NER → semantic → LLM → dedup → export.
Writes progress, metrics, and results to Supabase for real-time dashboard updates.

Author: Marcus AI Team
"""

import os
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from uuid import UUID
import asyncio

from supabase import create_client, Client

from extraction.config import ExtractionConfig
from extraction.extractors.base_extractor import ExtractedChunk
from extraction.extractors.ner_extractor import NERExtractor
from extraction.extractors.semantic_extractor import SemanticExtractor
from extraction.extractors.llm_extractor import LLMExtractor
from extraction.processors.chunker import TextChunker, TextChunk
from extraction.utils.deduplicator import Deduplicator

logger = logging.getLogger(__name__)

# =====================================================
# SUPABASE CLIENT
# =====================================================

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_ANON_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    logger.warning("Supabase credentials not found; orchestrator will run in offline mode")
    supabase: Optional[Client] = None
else:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


# =====================================================
# PIPELINE ORCHESTRATOR
# =====================================================

class PipelineOrchestrator:
    """
    Orchestrates the full extraction pipeline with Supabase integration.
    
    Stages:
    1. CHUNKING: Split text into processable chunks
    2. NER: Named entity recognition filtering
    3. SEMANTIC: Semantic similarity scoring
    4. LLM: LLM-based relevance validation (optional)
    5. DEDUP: Remove duplicate chunks
    6. EXPORT: Save results to Supabase
    
    Features:
    - Real-time progress updates to Supabase
    - Metrics tracking at each stage
    - Error recovery and logging
    - Configurable pipeline stages
    """
    
    def __init__(
        self,
        config: ExtractionConfig,
        user_id: str,
        job_id: str,
        document_id: str,
        enable_llm: bool = False,
        supabase_client: Optional[Client] = None
    ):
        """
        Initialize the pipeline orchestrator.
        
        Args:
            config: Extraction configuration
            user_id: User ID for RLS policies
            job_id: Job ID for tracking
            document_id: Source document ID
            enable_llm: Whether to run LLM validation stage
            supabase_client: Optional Supabase client (uses global if None)
        """
        self.config = config
        self.user_id = user_id
        self.job_id = job_id
        self.document_id = document_id
        self.enable_llm = enable_llm
        self.supabase = supabase_client or supabase
        
        # Initialize components
        self.chunker = TextChunker(config)
        self.ner_extractor = NERExtractor(config)
        self.semantic_extractor = SemanticExtractor(config)
        self.llm_extractor = LLMExtractor(config) if enable_llm else None
        self.deduplicator = Deduplicator(config)
        
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.info(f"Initialized pipeline orchestrator for job {job_id}")
    
    async def run(self, text: str, query: str = "Marcus Aurelius") -> Dict[str, Any]:
        """
        Run the full extraction pipeline.
        
        Args:
            text: Source text to process
            query: Extraction query
            
        Returns:
            Dictionary with results and statistics
        """
        self.logger.info(f"Starting pipeline for job {self.job_id}")
        await self._update_job_status("running", "chunking", 0)
        
        results = {
            "job_id": self.job_id,
            "document_id": self.document_id,
            "stages": {},
            "final_chunks": [],
            "metrics": {}
        }
        
        try:
            # Stage 1: Chunking
            self.logger.info("Stage 1: Chunking text")
            text_chunks = await self._run_chunking(text)
            results["stages"]["chunking"] = {
                "chunk_count": len(text_chunks),
                "status": "completed"
            }
            await self._update_job_status("running", "ner", 10)
            
            # Stage 2: NER Filtering
            self.logger.info("Stage 2: NER filtering")
            ner_chunks = await self._run_ner(text_chunks, query)
            results["stages"]["ner"] = {
                "chunk_count": len(ner_chunks),
                "filtered": len(text_chunks) - len(ner_chunks),
                "status": "completed"
            }
            await self._update_job_status("running", "semantic", 40)
            
            # Stage 3: Semantic Scoring
            self.logger.info("Stage 3: Semantic scoring")
            semantic_chunks = await self._run_semantic(ner_chunks, query)
            results["stages"]["semantic"] = {
                "chunk_count": len(semantic_chunks),
                "filtered": len(ner_chunks) - len(semantic_chunks),
                "status": "completed"
            }
            await self._update_job_status("running", "llm" if self.enable_llm else "dedup", 60)
            
            # Stage 4: LLM Validation (optional)
            if self.enable_llm and self.llm_extractor:
                self.logger.info("Stage 4: LLM validation")
                llm_chunks = await self._run_llm(semantic_chunks, query)
                results["stages"]["llm"] = {
                    "chunk_count": len(llm_chunks),
                    "filtered": len(semantic_chunks) - len(llm_chunks),
                    "status": "completed"
                }
                final_chunks = llm_chunks
                await self._update_job_status("running", "dedup", 80)
            else:
                final_chunks = semantic_chunks
                await self._update_job_status("running", "dedup", 70)
            
            # Stage 5: Deduplication
            self.logger.info("Stage 5: Deduplication")
            dedup_chunks = await self._run_dedup(final_chunks)
            results["stages"]["dedup"] = {
                "chunk_count": len(dedup_chunks),
                "duplicates_removed": len(final_chunks) - len(dedup_chunks),
                "status": "completed"
            }
            await self._update_job_status("running", "export", 90)
            
            # Stage 6: Export to Supabase
            self.logger.info("Stage 6: Exporting to Supabase")
            if self.supabase:
                await self._export_chunks(dedup_chunks)
            results["stages"]["export"] = {
                "chunk_count": len(dedup_chunks),
                "status": "completed"
            }
            
            results["final_chunks"] = [self._chunk_to_dict(c) for c in dedup_chunks]
            
            # Record metrics
            await self._record_metrics(results)
            
            # Mark job as completed
            await self._update_job_status("completed", "export", 100)
            
            self.logger.info(f"Pipeline completed for job {self.job_id}")
            return results
            
        except Exception as e:
            self.logger.error(f"Pipeline failed: {e}", exc_info=True)
            await self._update_job_status("failed", error_message=str(e))
            raise
    
    async def _run_chunking(self, text: str) -> List[TextChunk]:
        """Stage 1: Chunk the text."""
        return self.chunker.chunk_text(text, source=self.document_id)
    
    async def _run_ner(self, text_chunks: List[TextChunk], query: str) -> List[ExtractedChunk]:
        """Stage 2: NER filtering."""
        # Convert text to process NER
        text = "\n\n".join(chunk.text for chunk in text_chunks)
        return self.ner_extractor.extract(text, query)
    
    async def _run_semantic(self, chunks: List[ExtractedChunk], query: str) -> List[ExtractedChunk]:
        """Stage 3: Semantic similarity scoring."""
        # Convert ExtractedChunks to TextChunks for semantic extractor
        text_chunks = [
            TextChunk(
                text=c.text,
                start_pos=c.start_pos,
                end_pos=c.end_pos,
                chunk_id=i,
                token_count=len(c.text.split()),
                sentence_count=c.text.count('.') + 1
            )
            for i, c in enumerate(chunks)
        ]
        return self.semantic_extractor.search_similar_chunks(text_chunks, query)
    
    async def _run_llm(self, chunks: List[ExtractedChunk], query: str) -> List[ExtractedChunk]:
        """Stage 4: LLM validation."""
        if not self.llm_extractor:
            return chunks
        
        # Process chunks through LLM
        validated = []
        for chunk in chunks:
            try:
                score = await self._llm_score_chunk(chunk, query)
                if score >= self.config.llm_relevance_threshold:
                    chunk.metadata["llm_score"] = score
                    validated.append(chunk)
            except Exception as e:
                self.logger.warning(f"LLM validation failed for chunk: {e}")
                validated.append(chunk)  # Keep on error
        
        return validated
    
    async def _llm_score_chunk(self, chunk: ExtractedChunk, query: str) -> float:
        """Score a single chunk with LLM."""
        # Placeholder: implement actual LLM scoring
        return 8.5
    
    async def _run_dedup(self, chunks: List[ExtractedChunk]) -> List[ExtractedChunk]:
        """Stage 5: Remove duplicates."""
        chunk_dicts = [self._chunk_to_dict(c) for c in chunks]
        dedup_dicts = self.deduplicator.deduplicate_chunks(chunk_dicts)
        
        # Convert back to ExtractedChunk objects
        return [
            ExtractedChunk(
                text=d["text"],
                source=d["source"],
                start_pos=d["start_pos"],
                end_pos=d["end_pos"],
                metadata=d.get("metadata", {}),
                score=d.get("score", 0.0),
                relevance_reason=d.get("relevance_reason", "")
            )
            for d in dedup_dicts
        ]
    
    async def _export_chunks(self, chunks: List[ExtractedChunk]) -> None:
        """Stage 6: Export chunks to Supabase."""
        if not self.supabase:
            self.logger.warning("Supabase not configured; skipping export")
            return
        
        chunk_records = []
        for i, chunk in enumerate(chunks):
            record = {
                "job_id": self.job_id,
                "document_id": self.document_id,
                "text": chunk.text,
                "start_pos": chunk.start_pos,
                "end_pos": chunk.end_pos,
                "chunk_index": i,
                "ner_score": chunk.metadata.get("ner_score"),
                "semantic_score": chunk.score if "semantic" in chunk.metadata.get("extractor", "") else None,
                "llm_score": chunk.metadata.get("llm_score"),
                "final_score": chunk.score,
                "extractor_type": chunk.metadata.get("extractor", "unknown"),
                "entities": chunk.metadata.get("entities", []),
                "relevance_reason": chunk.relevance_reason,
                "metadata": chunk.metadata
            }
            chunk_records.append(record)
        
        # Batch insert
        if chunk_records:
            try:
                self.supabase.table("chunks").insert(chunk_records).execute()
                self.logger.info(f"Exported {len(chunk_records)} chunks to Supabase")
            except Exception as e:
                self.logger.error(f"Failed to export chunks: {e}")
    
    async def _update_job_status(
        self,
        status: str,
        stage: Optional[str] = None,
        progress: Optional[int] = None,
        error_message: Optional[str] = None
    ) -> None:
        """Update job status in Supabase."""
        if not self.supabase:
            return
        
        update_data: Dict[str, Any] = {"status": status}
        
        if stage:
            update_data["stage"] = stage
        if progress is not None:
            update_data["progress_percent"] = progress
        if error_message:
            update_data["error_message"] = error_message
        
        if status == "running" and "started_at" not in update_data:
            update_data["started_at"] = datetime.utcnow().isoformat()
        elif status in ("completed", "failed", "cancelled"):
            update_data["completed_at"] = datetime.utcnow().isoformat()
        
        try:
            self.supabase.table("jobs").update(update_data).eq("id", self.job_id).execute()
        except Exception as e:
            self.logger.error(f"Failed to update job status: {e}")
    
    async def _record_metrics(self, results: Dict[str, Any]) -> None:
        """Record pipeline metrics to Supabase."""
        if not self.supabase:
            return
        
        metrics = []
        
        # Active modules metric
        metrics.append({
            "user_id": self.user_id,
            "job_id": self.job_id,
            "metric_type": "active_modules",
            "metric_name": "pipeline_stages",
            "metric_value": len(results["stages"]),
            "metric_unit": "count",
            "metadata": {"stages": list(results["stages"].keys())}
        })
        
        # Chunk count metric
        final_count = len(results["final_chunks"])
        metrics.append({
            "user_id": self.user_id,
            "job_id": self.job_id,
            "metric_type": "conversations",
            "metric_name": "final_chunks",
            "metric_value": final_count,
            "metric_unit": "count"
        })
        
        try:
            self.supabase.table("metrics").insert(metrics).execute()
        except Exception as e:
            self.logger.error(f"Failed to record metrics: {e}")
    
    def _chunk_to_dict(self, chunk: ExtractedChunk) -> Dict[str, Any]:
        """Convert ExtractedChunk to dictionary."""
        return {
            "text": chunk.text,
            "source": chunk.source,
            "start_pos": chunk.start_pos,
            "end_pos": chunk.end_pos,
            "score": chunk.score,
            "relevance_reason": chunk.relevance_reason,
            "metadata": chunk.metadata
        }


# =====================================================
# ASYNC RUNNER (for background tasks)
# =====================================================

async def run_pipeline_async(
    text: str,
    query: str,
    user_id: str,
    job_id: str,
    document_id: str,
    config: Optional[ExtractionConfig] = None,
    enable_llm: bool = False
) -> Dict[str, Any]:
    """
    Async function to run pipeline in background.
    
    Can be called from FastAPI BackgroundTasks or a task queue.
    """
    config = config or ExtractionConfig()
    orchestrator = PipelineOrchestrator(
        config=config,
        user_id=user_id,
        job_id=job_id,
        document_id=document_id,
        enable_llm=enable_llm
    )
    
    return await orchestrator.run(text, query)


if __name__ == "__main__":
    # Test the orchestrator
    logging.basicConfig(level=logging.INFO)
    
    test_text = """
    Marcus Aurelius was Roman Emperor from 161 to 180 CE and a Stoic philosopher.
    He wrote Meditations, a series of personal writings on Stoic philosophy.
    His reign was marked by military conflicts and the Antonine Plague.
    Despite challenges, he remained committed to philosophical principles.
    """
    
    config = ExtractionConfig()
    
    async def test():
        orchestrator = PipelineOrchestrator(
            config=config,
            user_id="test-user",
            job_id="test-job",
            document_id="test-doc",
            enable_llm=False,
            supabase_client=None  # Offline mode
        )
        
        results = await orchestrator.run(test_text, "Marcus Aurelius philosophy")
        print("\n=== Pipeline Results ===")
        print(f"Stages: {list(results['stages'].keys())}")
        print(f"Final chunks: {len(results['final_chunks'])}")
        for stage, data in results["stages"].items():
            print(f"  {stage}: {data}")
    
    asyncio.run(test())

