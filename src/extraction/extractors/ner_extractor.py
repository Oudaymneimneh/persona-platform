"""
NER Extractor Module

This module provides Named Entity Recognition (NER) extraction functionality
optimized for finding chunks that mention Marcus Aurelius and related entities.

The NERExtractor uses spaCy's transformer-based model to identify PERSON, ORG,
and WORK_OF_ART entities, then scores chunks based on how well they match
target entities related to Marcus Aurelius.

Key Features:
- Transformer-based NER with high accuracy (en_core_web_trf)
- Multi-tier entity matching (primary, secondary, related)
- Batch processing for efficiency
- Contextual entity recognition
- Integration with token tracking

Author: Marcus AI Team
"""

from typing import List, Dict, Any, Set, Tuple
import logging
import spacy
from spacy.tokens import Doc

from extraction.config import ExtractionConfig
from extraction.extractors.base_extractor import BaseExtractor, ExtractedChunk
from extraction.processors.chunker import TextChunk

# Configure module logger
logger = logging.getLogger(__name__)


class NERExtractor(BaseExtractor):
    """
    Named Entity Recognition extractor for finding Marcus Aurelius references.
    
    This extractor uses spaCy's transformer model to identify named entities
    in text chunks and scores them based on relevance to Marcus Aurelius.
    It implements a multi-tier scoring system:
    
    - Primary entities (1.0): Direct mentions like "Marcus Aurelius"
    - Secondary entities (0.8): Related names like "Marcus", "Aurelius"
    - Related entities (0.6): Context terms like "Meditations", "Stoicism"
    
    The extractor can process individual chunks or batch process multiple chunks
    efficiently using spaCy's pipe() functionality.
    
    Example:
        >>> config = ExtractionConfig()
        >>> extractor = NERExtractor(config)
        >>> chunks = extractor.extract(text, query="Marcus Aurelius")
        >>> for chunk in chunks:
        ...     print(f"Score: {chunk.score}, Entities: {chunk.metadata['entities']}")
    """
    
    def __init__(self, config: ExtractionConfig):
        """
        Initialize the NER extractor with spaCy model and target entities.
        
        Loads the transformer-based spaCy model (en_core_web_trf) which provides
        state-of-the-art accuracy for named entity recognition. Also initializes
        the target entity lists for Marcus Aurelius detection.
        
        Args:
            config: ExtractionConfig instance with extraction parameters
            
        Raises:
            OSError: If spaCy model cannot be loaded (may need: python -m spacy download en_core_web_trf)
            TypeError: If config is not an ExtractionConfig instance
        """
        super().__init__(config)
        
        try:
            # Load spaCy transformer model for high-accuracy NER
            self.logger.info(f"Loading spaCy model: {config.ner_model_name}")
            self.nlp = spacy.load(config.ner_model_name)
            self.logger.info(
                f"Successfully loaded spaCy model with "
                f"{len(self.nlp.pipe_names)} pipeline components: {self.nlp.pipe_names}"
            )
        except OSError as e:
            self.logger.error(
                f"Failed to load spaCy model '{config.ner_model_name}'. "
                f"Please install it with: python -m spacy download {config.ner_model_name}"
            )
            raise OSError(
                f"spaCy model '{config.ner_model_name}' not found. "
                f"Run: python -m spacy download {config.ner_model_name}"
            ) from e
        
        # Initialize target entities for Marcus Aurelius
        self.target_entities = self._get_target_entities()
        
        # Cache for processed entity sets (for deduplication)
        self._entity_cache: Dict[str, Set[str]] = {}
        
        # Statistics tracking
        self.stats = {
            'total_chunks_processed': 0,
            'chunks_with_entities': 0,
            'total_entities_found': 0,
            'primary_matches': 0,
            'secondary_matches': 0,
            'related_matches': 0
        }
        
        self.logger.info(
            f"Initialized NERExtractor with {len(self.target_entities['primary'])} "
            f"primary, {len(self.target_entities['secondary'])} secondary, and "
            f"{len(self.target_entities['related'])} related target entities"
        )
    
    def extract(self, text: str, query: str) -> List[ExtractedChunk]:
        """
        Extract chunks mentioning Marcus Aurelius using NER.
        
        This method:
        1. Validates input text and query
        2. Chunks the text using the configured chunker
        3. Processes each chunk with NER
        4. Scores chunks based on entity matches
        5. Filters and sorts results
        
        Args:
            text: The source text to extract from (e.g., Gibbon's volume)
            query: The search query (used for source tracking, typically "Marcus Aurelius")
            
        Returns:
            List of ExtractedChunk objects sorted by relevance score (highest first)
            
        Raises:
            ValueError: If text or query is empty
            
        Example:
            >>> extractor = NERExtractor(config)
            >>> text = "Marcus Aurelius was a Roman emperor and Stoic philosopher..."
            >>> chunks = extractor.extract(text, "Marcus Aurelius")
            >>> print(f"Found {len(chunks)} relevant chunks")
        """
        # Validate inputs
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
        
        text_length = len(text)
        self.logger.info(
            f"Starting NER extraction for query '{query}' on {text_length} chars"
        )
        
        try:
            # Import chunker to split text
            from extraction.processors.chunker import TextChunker
            
            # Create chunker and split text
            chunker = TextChunker(self.config)
            text_chunks = chunker.chunk_text(text, source=query)
            
            self.logger.info(f"Split text into {len(text_chunks)} chunks for NER processing")
            
            if not text_chunks:
                self.logger.warning("No chunks created from text")
                return []
            
            # Process chunks with NER
            extracted_chunks = self.find_entities_in_chunks(text_chunks)
            
            self.logger.info(
                f"Found {len(extracted_chunks)} chunks with entity matches "
                f"out of {len(text_chunks)} total chunks"
            )
            
            # Filter by threshold
            filtered_chunks = self.filter_by_threshold(extracted_chunks)
            
            # Sort by score (highest first)
            sorted_chunks = self._sort_chunks_by_score(filtered_chunks)
            
            # Log extraction statistics
            self._log_extraction_stats(
                text_length=text_length,
                query=query,
                chunks_extracted=len(extracted_chunks),
                chunks_after_filter=len(sorted_chunks)
            )
            
            # Log detailed statistics
            self._log_ner_statistics()
            
            return sorted_chunks
            
        except Exception as e:
            self.logger.error(f"Error during NER extraction: {e}", exc_info=True)
            raise
    
    def find_entities_in_chunks(self, chunks: List[TextChunk]) -> List[ExtractedChunk]:
        """
        Batch process chunks to find entity matches.
        
        Uses spaCy's efficient pipe() method to process multiple chunks in parallel.
        This is significantly faster than processing chunks one at a time, especially
        with transformer models.
        
        Args:
            chunks: List of TextChunk objects to process
            
        Returns:
            List of ExtractedChunk objects for chunks with entity matches
            
        Example:
            >>> chunker = TextChunker(config)
            >>> text_chunks = chunker.chunk_text(long_text)
            >>> extracted = extractor.find_entities_in_chunks(text_chunks)
            >>> print(f"Found entities in {len(extracted)} of {len(text_chunks)} chunks")
        """
        if not chunks:
            self.logger.warning("No chunks provided for entity extraction")
            return []
        
        self.logger.info(f"Batch processing {len(chunks)} chunks with spaCy NER")
        
        extracted_chunks: List[ExtractedChunk] = []
        
        try:
            # Extract texts from chunks for batch processing
            chunk_texts = [chunk.text for chunk in chunks]
            
            # Process all chunks in batch using spaCy's pipe (efficient)
            # disable unnecessary pipeline components for speed
            docs = list(self.nlp.pipe(
                chunk_texts,
                batch_size=50,
                disable=["tok2vec"] if "tok2vec" in self.nlp.pipe_names else []
            ))
            
            self.logger.debug(f"Processed {len(docs)} documents with spaCy")
            
            # Process each doc with its corresponding chunk
            for chunk, doc in zip(chunks, docs):
                result = self._process_chunk_with_doc(chunk, doc)
                
                # Only keep chunks with entity matches
                if result['has_target'] and result['score'] > 0:
                    # Create ExtractedChunk
                    extracted_chunk = self._create_chunk(
                        text=chunk.text,
                        source=chunk.metadata.get('source', 'unknown'),
                        start_pos=chunk.start_pos,
                        end_pos=chunk.end_pos,
                        score=result['score'],
                        relevance_reason=result['relevance_reason'],
                        entities=result['entities'],
                        entity_labels=result['entity_labels'],
                        matched_targets=result['matched_targets'],
                        entity_count=len(result['entities'])
                    )
                    
                    extracted_chunks.append(extracted_chunk)
                    self.stats['chunks_with_entities'] += 1
                
                self.stats['total_chunks_processed'] += 1
            
            self.logger.info(
                f"Extracted {len(extracted_chunks)} chunks with entity matches "
                f"({len(extracted_chunks) / len(chunks) * 100:.1f}% of chunks)"
            )
            
            return extracted_chunks
            
        except Exception as e:
            self.logger.error(f"Error in batch entity processing: {e}", exc_info=True)
            raise
    
    def _process_chunk_with_doc(
        self, 
        chunk: TextChunk, 
        doc: Doc
    ) -> Dict[str, Any]:
        """
        Process a single chunk with its spaCy Doc to extract entities.
        
        This is a helper method that analyzes the entities in a processed spaCy Doc
        and determines matches with target entities, calculates scores, and builds
        detailed metadata.
        
        Args:
            chunk: Original TextChunk object
            doc: Processed spaCy Doc with NER annotations
            
        Returns:
            Dictionary containing:
                - entities: List of entity texts found
                - entity_labels: List of entity labels (PERSON, ORG, etc.)
                - has_target: Boolean indicating if target entities found
                - score: Relevance score (0.0 to 1.0)
                - matched_targets: List of matched target entity names
                - relevance_reason: Human-readable explanation
        """
        # Extract entities from doc
        entities = []
        entity_labels = []
        
        for ent in doc.ents:
            # We're primarily interested in PERSON, ORG, and WORK_OF_ART entities
            if ent.label_ in ['PERSON', 'ORG', 'WORK_OF_ART', 'GPE', 'NORP']:
                entities.append(ent.text)
                entity_labels.append(ent.label_)
        
        self.stats['total_entities_found'] += len(entities)
        
        # Calculate NER score based on entity matches
        score, matched_targets, match_type = self._calculate_ner_score(entities)
        
        # Update statistics
        if match_type == 'primary':
            self.stats['primary_matches'] += 1
        elif match_type == 'secondary':
            self.stats['secondary_matches'] += 1
        elif match_type == 'related':
            self.stats['related_matches'] += 1
        
        # Determine if this chunk has target entities
        has_target = score > 0.0
        
        # Build relevance reason
        if has_target:
            relevance_reason = (
                f"{match_type.capitalize()} entity match: {', '.join(matched_targets[:3])}"
                if matched_targets else f"{match_type.capitalize()} entity match"
            )
        else:
            relevance_reason = "No target entity matches"
        
        return {
            'entities': entities,
            'entity_labels': entity_labels,
            'has_target': has_target,
            'score': score,
            'matched_targets': matched_targets,
            'relevance_reason': relevance_reason
        }
    
    def _calculate_ner_score(
        self, 
        entities: List[str]
    ) -> Tuple[float, List[str], str]:
        """
        Calculate relevance score based on entity matches.
        
        Implements a tiered scoring system:
        - Primary entities (1.0): "Marcus Aurelius", "Marcus Annius Verus"
        - Secondary entities (0.8): "Marcus", "Aurelius", "the emperor"
        - Related entities (0.6): "Meditations", "Stoicism", "philosopher"
        
        The score is the highest match found. Multiple matches of the same
        tier don't increase the score, but are tracked for metadata.
        
        Args:
            entities: List of entity texts extracted from the chunk
            
        Returns:
            Tuple of (score, matched_targets, match_type) where:
                - score: Float between 0.0 and 1.0
                - matched_targets: List of matched entity strings
                - match_type: String indicating tier ('primary', 'secondary', 'related', 'none')
                
        Example:
            >>> entities = ["Marcus Aurelius", "Rome", "philosopher"]
            >>> score, matches, type_ = extractor._calculate_ner_score(entities)
            >>> print(f"{score} - {type_}: {matches}")
            1.0 - primary: ['Marcus Aurelius']
        """
        if not entities:
            return 0.0, [], 'none'
        
        # Convert entities to lowercase for case-insensitive matching
        entities_lower = [e.lower() for e in entities]
        
        matched_targets = []
        best_score = 0.0
        match_type = 'none'
        
        # Check primary entities first (highest priority)
        for entity_lower, entity_original in zip(entities_lower, entities):
            for primary in self.target_entities['primary']:
                if primary.lower() in entity_lower or entity_lower in primary.lower():
                    matched_targets.append(entity_original)
                    best_score = 1.0
                    match_type = 'primary'
        
        # Check secondary entities if no primary match
        if best_score < 1.0:
            for entity_lower, entity_original in zip(entities_lower, entities):
                for secondary in self.target_entities['secondary']:
                    if secondary.lower() in entity_lower or entity_lower in secondary.lower():
                        if entity_original not in matched_targets:
                            matched_targets.append(entity_original)
                        if best_score < 0.8:
                            best_score = 0.8
                            match_type = 'secondary'
        
        # Check related entities if no higher match
        if best_score < 0.8:
            for entity_lower, entity_original in zip(entities_lower, entities):
                for related in self.target_entities['related']:
                    if related.lower() in entity_lower or entity_lower in related.lower():
                        if entity_original not in matched_targets:
                            matched_targets.append(entity_original)
                        if best_score < 0.6:
                            best_score = 0.6
                            match_type = 'related'
        
        # Also check the full text of entities for compound matches
        # (e.g., "Marcus Aurelius Antoninus")
        entities_text = " ".join(entities_lower)
        
        # Additional primary check in combined text
        if best_score < 1.0:
            for primary in self.target_entities['primary']:
                if primary.lower() in entities_text:
                    matched_targets.append(primary)
                    best_score = 1.0
                    match_type = 'primary'
                    break
        
        return best_score, matched_targets, match_type
    
    def _get_target_entities(self) -> Dict[str, Set[str]]:
        """
        Get target entities for Marcus Aurelius detection.
        
        Defines three tiers of entities:
        
        **Primary (1.0)**: Direct references to Marcus Aurelius by name
        - "Marcus Aurelius"
        - "Marcus Annius Verus" (birth name)
        - "Caesar Marcus Aurelius"
        - "Emperor Marcus Aurelius"
        - "Marcus Aurelius Antoninus"
        
        **Secondary (0.8)**: Name components and titles
        - "Marcus"
        - "Aurelius"
        - "Antoninus"
        - "the emperor" (when in context)
        
        **Related (0.6)**: Associated works, concepts, and roles
        - "Meditations"
        - "Stoicism", "Stoic"
        - "philosopher emperor"
        - "philosopher king"
        - "Antonine dynasty"
        
        Returns:
            Dictionary with 'primary', 'secondary', and 'related' entity sets
            
        Note:
            This is designed specifically for extracting Marcus Aurelius content
            from Gibbon's History. Adjust entities based on your source material.
        """
        return {
            'primary': {
                'Marcus Aurelius',
                'Marcus Annius Verus',
                'Caesar Marcus Aurelius',
                'Emperor Marcus Aurelius',
                'Marcus Aurelius Antoninus',
                'M. Aurelius',
                'M. Aurelius Antoninus'
            },
            'secondary': {
                'Marcus',
                'Aurelius',
                'Antoninus',
                'the emperor',
                'the philosopher',
                'the sovereign',
                'Caesar',
                'Augustus'  # Often used as title for emperors
            },
            'related': {
                'Meditations',
                'Stoicism',
                'Stoic',
                'Stoics',
                'philosopher emperor',
                'philosopher king',
                'Antonine',
                'Antonine dynasty',
                'Antonines',
                'Faustina',  # His wife
                'Commodus',  # His son
                'Lucius Verus',  # Co-emperor
                'Epictetus',  # His Stoic influence
                'the five good emperors'
            }
        }
    
    def _log_ner_statistics(self) -> None:
        """
        Log detailed NER extraction statistics.
        
        Provides insights into:
        - Total chunks processed
        - Percentage with entity matches
        - Distribution of match types (primary/secondary/related)
        - Average entities per chunk
        """
        if self.stats['total_chunks_processed'] == 0:
            return
        
        match_rate = (
            self.stats['chunks_with_entities'] / 
            self.stats['total_chunks_processed'] * 100
        )
        
        avg_entities = (
            self.stats['total_entities_found'] / 
            self.stats['total_chunks_processed']
        )
        
        self.logger.info("=" * 60)
        self.logger.info("NER EXTRACTION STATISTICS")
        self.logger.info("=" * 60)
        self.logger.info(f"Total chunks processed: {self.stats['total_chunks_processed']}")
        self.logger.info(f"Chunks with entity matches: {self.stats['chunks_with_entities']} ({match_rate:.1f}%)")
        self.logger.info(f"Total entities found: {self.stats['total_entities_found']}")
        self.logger.info(f"Average entities per chunk: {avg_entities:.2f}")
        self.logger.info(f"Match type distribution:")
        self.logger.info(f"  - Primary matches: {self.stats['primary_matches']}")
        self.logger.info(f"  - Secondary matches: {self.stats['secondary_matches']}")
        self.logger.info(f"  - Related matches: {self.stats['related_matches']}")
        self.logger.info("=" * 60)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get extraction statistics.
        
        Returns:
            Dictionary containing all statistics tracked during extraction
            
        Example:
            >>> stats = extractor.get_statistics()
            >>> print(f"Match rate: {stats['match_rate']:.1f}%")
        """
        stats = self.stats.copy()
        
        # Calculate derived statistics
        if stats['total_chunks_processed'] > 0:
            stats['match_rate'] = (
                stats['chunks_with_entities'] / 
                stats['total_chunks_processed'] * 100
            )
            stats['avg_entities_per_chunk'] = (
                stats['total_entities_found'] / 
                stats['total_chunks_processed']
            )
        else:
            stats['match_rate'] = 0.0
            stats['avg_entities_per_chunk'] = 0.0
        
        return stats
    
    def reset_statistics(self) -> None:
        """Reset statistics counters to zero."""
        self.stats = {
            'total_chunks_processed': 0,
            'chunks_with_entities': 0,
            'total_entities_found': 0,
            'primary_matches': 0,
            'secondary_matches': 0,
            'related_matches': 0
        }
        self.logger.info("Statistics reset")


if __name__ == '__main__':
    # Configure logging for standalone testing
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("NER Extractor Module - Component Test\n")
    print("=" * 60)
    
    # Test configuration
    print("\n1. Initializing NER Extractor...")
    try:
        config = ExtractionConfig()
        extractor = NERExtractor(config)
        print(f"✓ Successfully initialized {extractor.get_extractor_name()}")
        print(f"  spaCy model loaded: {config.ner_model_name}")
        print(f"  Target entities defined: "
              f"{len(extractor.target_entities['primary'])} primary, "
              f"{len(extractor.target_entities['secondary'])} secondary, "
              f"{len(extractor.target_entities['related'])} related")
    except OSError as e:
        print(f"✗ Failed to load spaCy model: {e}")
        print(f"  Please run: python -m spacy download en_core_web_trf")
        exit(1)
    
    # Test extraction on sample text
    print("\n2. Testing NER extraction on sample text...")
    sample_text = """
    Marcus Aurelius was Roman emperor from 161 to 180 and a Stoic philosopher.
    He was the last of the rulers known as the Five Good Emperors, and the last
    emperor of the Pax Romana, an age of relative peace and stability for the
    Roman Empire. Marcus Aurelius was born during the reign of Hadrian to the
    emperor's nephew, the praetor Marcus Annius Verus, and the heiress Domitia
    Calvilla. His father died when he was three, and his mother and grandfather
    raised Marcus. After his adoptive father Antoninus Pius died in 161, Marcus
    Aurelius acceded to the throne alongside his adoptive brother, who took the
    name Lucius Verus. The Meditations, a work of Stoic philosophy, is his most
    famous work and is still read today.
    """
    
    try:
        chunks = extractor.extract(sample_text, query="Marcus Aurelius")
        print(f"✓ Extracted {len(chunks)} relevant chunks")
        
        if chunks:
            print("\n  Top chunk:")
            top_chunk = chunks[0]
            print(f"    Score: {top_chunk.score}")
            print(f"    Entities: {top_chunk.metadata.get('entities', [])[:5]}")
            print(f"    Reason: {top_chunk.relevance_reason}")
            print(f"    Text preview: {top_chunk.text[:100]}...")
    except Exception as e:
        print(f"✗ Extraction failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Test scoring
    print("\n3. Testing entity scoring...")
    test_entities = [
        (['Marcus Aurelius', 'Rome'], 'Should score 1.0 (primary)'),
        (['Marcus', 'emperor'], 'Should score 0.8 (secondary)'),
        (['Meditations', 'Stoicism'], 'Should score 0.6 (related)'),
        (['Julius Caesar', 'Nero'], 'Should score 0.0 (no match)')
    ]
    
    for entities, expected in test_entities:
        score, matches, match_type = extractor._calculate_ner_score(entities)
        print(f"  {entities}: {score} ({match_type}) - {expected}")
    
    # Display statistics
    print("\n4. Extraction statistics:")
    stats = extractor.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 60)
    print("NER Extractor tests complete! ✓")
    print("\nNext: Use NERExtractor in the full extraction pipeline")





