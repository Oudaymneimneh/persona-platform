"""
Extraction Configuration Module

This module provides configuration settings optimized for HIGH PRECISION extraction
(Scenario B - Clean Dataset). The configuration prioritizes quality over quantity,
with stricter thresholds and additional validation to ensure only the most relevant
passages about Marcus Aurelius are extracted.

Strategy:
- Higher semantic similarity thresholds to reduce false positives
- Stricter LLM relevance scoring
- Entity matching requirements
- Minimum quality filters
- Deduplication enabled by default

Author: Marcus AI Team
"""

from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Optional, Dict, Any
import os
import json
import logging

# Configure module logger
logger = logging.getLogger(__name__)


@dataclass
class ExtractionConfig:
    """
    Configuration for high-precision extraction pipeline.
    
    This configuration is optimized for extracting clean, high-quality passages
    about Marcus Aurelius from diverse text sources. It prioritizes precision
    over recall, ensuring that extracted passages are highly relevant and accurate.
    
    Attributes:
        embedding_model_name: Sentence transformer model for semantic similarity
        ner_model_name: spaCy model for named entity recognition
        llm_model_name: Claude model for relevance validation
        
        semantic_similarity_threshold: Minimum cosine similarity (0.75 = high precision)
        llm_relevance_threshold: Minimum LLM score out of 10 (8.5 = very relevant)
        min_confidence_score: Additional confidence filter (0.80 = 80%)
        
        chunk_size: Maximum tokens per chunk for processing
        chunk_overlap: Overlap between chunks to preserve context
        context_sentences_before: Number of sentences before target for context
        context_sentences_after: Number of sentences after target for context
        
        llm_temperature: Temperature for LLM calls (0.2 = more deterministic)
        llm_max_tokens: Maximum tokens in LLM response
        
        require_entity_match: Must mention Marcus/emperor/philosopher
        min_chunk_length: Minimum character length for chunks
        deduplicate: Remove duplicate passages
        
        data_dir: Base directory for data files
        output_dir: Directory for extraction outputs
    """
    
    # Model Settings
    embedding_model_name: str = 'all-mpnet-base-v2'
    ner_model_name: str = 'en_core_web_trf'
    llm_model_name: str = 'claude-3-5-sonnet-20241022'
    
    # Extraction Thresholds - STRICTER for high precision
    semantic_similarity_threshold: float = 0.75  # Higher than default (was 0.65)
    llm_relevance_threshold: float = 8.5         # Higher than default (was 7.0)
    min_confidence_score: float = 0.80           # NEW: Additional filter
    
    # Chunk Settings
    chunk_size: int = 512
    chunk_overlap: int = 50
    context_sentences_before: int = 2
    context_sentences_after: int = 2
    
    # LLM Settings
    llm_temperature: float = 0.2        # Lower for more consistent validation (was 0.3)
    llm_max_tokens: int = 1000
    
    # Quality Control - NEW
    require_entity_match: bool = True   # Must mention Marcus/emperor/philosopher
    min_chunk_length: int = 100         # Skip very short chunks
    deduplicate: bool = True            # Remove duplicates
    
    # File Paths
    data_dir: Path = field(default_factory=lambda: Path('data'))
    output_dir: Path = field(default_factory=lambda: Path('output'))
    
    def __post_init__(self):
        """
        Validate configuration parameters and initialize paths.
        
        This method performs several validation checks to ensure configuration
        values are within acceptable ranges for high-precision extraction.
        It also ensures all necessary directories exist.
        
        Raises:
            ValueError: If any configuration parameter is invalid
        """
        # Log configuration mode
        logger.info("=" * 60)
        logger.info("EXTRACTION CONFIGURATION: HIGH PRECISION MODE")
        logger.info("Optimized for CLEAN DATASET (Scenario B)")
        logger.info("=" * 60)
        
        # Validate semantic similarity threshold (stricter range)
        if not 0.70 <= self.semantic_similarity_threshold <= 0.85:
            raise ValueError(
                f"semantic_similarity_threshold must be between 0.70 and 0.85 "
                f"for high precision mode. Got: {self.semantic_similarity_threshold}"
            )
        logger.info(
            f"Semantic similarity threshold: {self.semantic_similarity_threshold} "
            f"(high precision)"
        )
        
        # Validate LLM relevance threshold (stricter range)
        if not 8.0 <= self.llm_relevance_threshold <= 10.0:
            raise ValueError(
                f"llm_relevance_threshold must be between 8.0 and 10.0 "
                f"for high precision mode. Got: {self.llm_relevance_threshold}"
            )
        logger.info(
            f"LLM relevance threshold: {self.llm_relevance_threshold}/10.0 "
            f"(very strict)"
        )
        
        # Validate minimum confidence score
        if not 0.0 <= self.min_confidence_score <= 1.0:
            raise ValueError(
                f"min_confidence_score must be between 0.0 and 1.0. "
                f"Got: {self.min_confidence_score}"
            )
        logger.info(
            f"Minimum confidence score: {self.min_confidence_score} "
            f"({self.min_confidence_score * 100}%)"
        )
        
        # Validate chunk settings
        if self.chunk_size <= self.chunk_overlap:
            raise ValueError(
                f"chunk_size ({self.chunk_size}) must be greater than "
                f"chunk_overlap ({self.chunk_overlap})"
            )
        logger.info(
            f"Chunk settings: size={self.chunk_size}, overlap={self.chunk_overlap}"
        )
        
        # Validate chunk length
        if self.min_chunk_length < 0:
            raise ValueError(
                f"min_chunk_length must be non-negative. Got: {self.min_chunk_length}"
            )
        
        # Validate context settings
        if self.context_sentences_before < 0 or self.context_sentences_after < 0:
            raise ValueError(
                "context_sentences_before and context_sentences_after must be non-negative"
            )
        
        # Validate LLM settings
        if not 0.0 <= self.llm_temperature <= 1.0:
            raise ValueError(
                f"llm_temperature must be between 0.0 and 1.0. "
                f"Got: {self.llm_temperature}"
            )
        
        if self.llm_max_tokens <= 0:
            raise ValueError(
                f"llm_max_tokens must be positive. Got: {self.llm_max_tokens}"
            )
        
        # Convert string paths to Path objects if needed
        if isinstance(self.data_dir, str):
            self.data_dir = Path(self.data_dir)
        if isinstance(self.output_dir, str):
            self.output_dir = Path(self.output_dir)
        
        # Create directories if they don't exist
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Data directory: {self.data_dir.absolute()}")
            
            self.output_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Output directory: {self.output_dir.absolute()}")
        except Exception as e:
            logger.error(f"Failed to create directories: {e}")
            raise ValueError(f"Could not create required directories: {e}")
        
        # Log quality control settings
        logger.info(f"Quality control enabled:")
        logger.info(f"  - Entity matching required: {self.require_entity_match}")
        logger.info(f"  - Minimum chunk length: {self.min_chunk_length} chars")
        logger.info(f"  - Deduplication: {self.deduplicate}")
        logger.info(f"Mode: {self.get_mode().upper()}")
        logger.info("Configured for HIGH PRECISION / CLEAN DATASET")
        logger.info("=" * 60)
    
    def save_to_file(self, filepath: Path) -> None:
        """
        Save configuration to a JSON file.
        
        Args:
            filepath: Path where configuration should be saved
            
        Raises:
            IOError: If file cannot be written
        """
        try:
            # Convert Path objects to strings for JSON serialization
            config_dict = asdict(self)
            config_dict['data_dir'] = str(self.data_dir)
            config_dict['output_dir'] = str(self.output_dir)
            
            # Ensure parent directory exists
            filepath = Path(filepath)
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            # Write configuration to file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Configuration saved to: {filepath.absolute()}")
            
        except Exception as e:
            logger.error(f"Failed to save configuration to {filepath}: {e}")
            raise IOError(f"Could not save configuration: {e}")
    
    @classmethod
    def load_from_file(cls, filepath: Path) -> 'ExtractionConfig':
        """
        Load configuration from a JSON file.
        
        Args:
            filepath: Path to configuration file
            
        Returns:
            ExtractionConfig instance with loaded settings
            
        Raises:
            FileNotFoundError: If configuration file doesn't exist
            ValueError: If configuration file is invalid
        """
        try:
            filepath = Path(filepath)
            
            if not filepath.exists():
                raise FileNotFoundError(f"Configuration file not found: {filepath}")
            
            # Load configuration from file
            with open(filepath, 'r', encoding='utf-8') as f:
                config_dict = json.load(f)
            
            # Convert path strings back to Path objects
            if 'data_dir' in config_dict:
                config_dict['data_dir'] = Path(config_dict['data_dir'])
            if 'output_dir' in config_dict:
                config_dict['output_dir'] = Path(config_dict['output_dir'])
            
            logger.info(f"Configuration loaded from: {filepath.absolute()}")
            
            return cls(**config_dict)
            
        except FileNotFoundError:
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in configuration file {filepath}: {e}")
            raise ValueError(f"Configuration file contains invalid JSON: {e}")
        except Exception as e:
            logger.error(f"Failed to load configuration from {filepath}: {e}")
            raise ValueError(f"Could not load configuration: {e}")
    
    @classmethod
    def from_env(cls) -> 'ExtractionConfig':
        """
        Create configuration from environment variables.
        
        Environment variables override default values. Supported variables:
        - EMBEDDING_MODEL_NAME
        - NER_MODEL_NAME
        - LLM_MODEL_NAME
        - SEMANTIC_SIMILARITY_THRESHOLD
        - LLM_RELEVANCE_THRESHOLD
        - MIN_CONFIDENCE_SCORE
        - CHUNK_SIZE
        - CHUNK_OVERLAP
        - LLM_TEMPERATURE
        - LLM_MAX_TOKENS
        - REQUIRE_ENTITY_MATCH (true/false)
        - MIN_CHUNK_LENGTH
        - DEDUPLICATE (true/false)
        - DATA_DIR
        - OUTPUT_DIR
        
        Returns:
            ExtractionConfig instance with environment-based settings
            
        Raises:
            ValueError: If environment variable values are invalid
        """
        try:
            # Create kwargs dict from environment variables
            kwargs: Dict[str, Any] = {}
            
            # String parameters
            if 'EMBEDDING_MODEL_NAME' in os.environ:
                kwargs['embedding_model_name'] = os.environ['EMBEDDING_MODEL_NAME']
            if 'NER_MODEL_NAME' in os.environ:
                kwargs['ner_model_name'] = os.environ['NER_MODEL_NAME']
            if 'LLM_MODEL_NAME' in os.environ:
                kwargs['llm_model_name'] = os.environ['LLM_MODEL_NAME']
            
            # Float parameters
            if 'SEMANTIC_SIMILARITY_THRESHOLD' in os.environ:
                kwargs['semantic_similarity_threshold'] = float(
                    os.environ['SEMANTIC_SIMILARITY_THRESHOLD']
                )
            if 'LLM_RELEVANCE_THRESHOLD' in os.environ:
                kwargs['llm_relevance_threshold'] = float(
                    os.environ['LLM_RELEVANCE_THRESHOLD']
                )
            if 'MIN_CONFIDENCE_SCORE' in os.environ:
                kwargs['min_confidence_score'] = float(
                    os.environ['MIN_CONFIDENCE_SCORE']
                )
            if 'LLM_TEMPERATURE' in os.environ:
                kwargs['llm_temperature'] = float(os.environ['LLM_TEMPERATURE'])
            
            # Integer parameters
            if 'CHUNK_SIZE' in os.environ:
                kwargs['chunk_size'] = int(os.environ['CHUNK_SIZE'])
            if 'CHUNK_OVERLAP' in os.environ:
                kwargs['chunk_overlap'] = int(os.environ['CHUNK_OVERLAP'])
            if 'LLM_MAX_TOKENS' in os.environ:
                kwargs['llm_max_tokens'] = int(os.environ['LLM_MAX_TOKENS'])
            if 'MIN_CHUNK_LENGTH' in os.environ:
                kwargs['min_chunk_length'] = int(os.environ['MIN_CHUNK_LENGTH'])
            if 'CONTEXT_SENTENCES_BEFORE' in os.environ:
                kwargs['context_sentences_before'] = int(
                    os.environ['CONTEXT_SENTENCES_BEFORE']
                )
            if 'CONTEXT_SENTENCES_AFTER' in os.environ:
                kwargs['context_sentences_after'] = int(
                    os.environ['CONTEXT_SENTENCES_AFTER']
                )
            
            # Boolean parameters
            if 'REQUIRE_ENTITY_MATCH' in os.environ:
                kwargs['require_entity_match'] = os.environ[
                    'REQUIRE_ENTITY_MATCH'
                ].lower() in ('true', '1', 'yes')
            if 'DEDUPLICATE' in os.environ:
                kwargs['deduplicate'] = os.environ['DEDUPLICATE'].lower() in (
                    'true', '1', 'yes'
                )
            
            # Path parameters
            if 'DATA_DIR' in os.environ:
                kwargs['data_dir'] = Path(os.environ['DATA_DIR'])
            if 'OUTPUT_DIR' in os.environ:
                kwargs['output_dir'] = Path(os.environ['OUTPUT_DIR'])
            
            logger.info(
                f"Configuration loaded from environment "
                f"({len(kwargs)} parameters overridden)"
            )
            
            return cls(**kwargs)
            
        except ValueError as e:
            logger.error(f"Invalid environment variable value: {e}")
            raise ValueError(f"Invalid environment configuration: {e}")
        except Exception as e:
            logger.error(f"Failed to load configuration from environment: {e}")
            raise ValueError(f"Could not create configuration from environment: {e}")
    
    def get_mode(self) -> str:
        """
        Determine the extraction mode based on threshold settings.
        
        Returns:
            String indicating mode: "high_precision", "balanced", or "high_recall"
        """
        if (self.semantic_similarity_threshold >= 0.75 and 
            self.llm_relevance_threshold >= 8.0):
            return "high_precision"
        elif (self.semantic_similarity_threshold >= 0.65 and 
              self.llm_relevance_threshold >= 7.0):
            return "balanced"
        else:
            return "high_recall"
    
    def __repr__(self) -> str:
        """
        Return detailed string representation of configuration.
        
        Returns:
            Formatted string with all configuration parameters
        """
        mode = self.get_mode()
        return (
            f"ExtractionConfig(\n"
            f"  mode={mode},\n"
            f"  models=(\n"
            f"    embedding='{self.embedding_model_name}',\n"
            f"    ner='{self.ner_model_name}',\n"
            f"    llm='{self.llm_model_name}'\n"
            f"  ),\n"
            f"  thresholds=(\n"
            f"    semantic_similarity={self.semantic_similarity_threshold},\n"
            f"    llm_relevance={self.llm_relevance_threshold},\n"
            f"    min_confidence={self.min_confidence_score}\n"
            f"  ),\n"
            f"  chunk_settings=(\n"
            f"    size={self.chunk_size},\n"
            f"    overlap={self.chunk_overlap},\n"
            f"    context_before={self.context_sentences_before},\n"
            f"    context_after={self.context_sentences_after}\n"
            f"  ),\n"
            f"  quality_control=(\n"
            f"    require_entity_match={self.require_entity_match},\n"
            f"    min_chunk_length={self.min_chunk_length},\n"
            f"    deduplicate={self.deduplicate}\n"
            f"  ),\n"
            f"  llm_settings=(\n"
            f"    temperature={self.llm_temperature},\n"
            f"    max_tokens={self.llm_max_tokens}\n"
            f"  ),\n"
            f"  paths=(\n"
            f"    data_dir='{self.data_dir}',\n"
            f"    output_dir='{self.output_dir}'\n"
            f"  )\n"
            f")"
        )


# Convenience function for quick configuration creation
def create_high_precision_config(
    data_dir: Optional[Path] = None,
    output_dir: Optional[Path] = None
) -> ExtractionConfig:
    """
    Create a high-precision extraction configuration with optional path overrides.
    
    Args:
        data_dir: Optional custom data directory
        output_dir: Optional custom output directory
        
    Returns:
        ExtractionConfig instance configured for high precision
    """
    kwargs = {}
    if data_dir is not None:
        kwargs['data_dir'] = data_dir
    if output_dir is not None:
        kwargs['output_dir'] = output_dir
    
    return ExtractionConfig(**kwargs)


if __name__ == '__main__':
    # Configure logging for standalone execution
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Demonstrate configuration creation and usage
    print("Creating high-precision extraction configuration...\n")
    
    config = ExtractionConfig()
    print(config)
    print(f"\nMode: {config.get_mode()}")
    
    # Save to file
    config_path = Path('output/extraction_config.json')
    config.save_to_file(config_path)
    print(f"\nConfiguration saved to: {config_path}")
    
    # Load from file
    loaded_config = ExtractionConfig.load_from_file(config_path)
    print(f"\nConfiguration loaded successfully")
    print(f"Modes match: {config.get_mode() == loaded_config.get_mode()}")





