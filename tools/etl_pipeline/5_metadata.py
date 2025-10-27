"""
Step 5: Metadata Extraction

Auto-extracts themes, keywords, entities using ML.

Tools (best-in-class):
- spaCy: Production NLP (entities, POS tagging)
- scikit-learn: TF-IDF for keywords
- TextBlob: Sentiment analysis
- Custom: Theme classification

Mental models:
- Automation > Manual: ML scales, humans don't
- Ensemble Methods: Multiple signals = better accuracy
- Fail Gracefully: Return partial metadata if full extraction fails
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Set
import json
from collections import Counter
import re

logger = logging.getLogger(__name__)


class MetadataExtractor:
    """
    Extracts metadata from text using ML.
    
    Extracts:
    - Keywords (TF-IDF)
    - Themes (custom classification)
    - Named entities (spaCy)
    - Sentiment/tone (TextBlob)
    - Length category
    - Difficulty estimate
    """
    
    # Stoic themes (domain knowledge)
    STOIC_THEMES = {
        'control': ['control', 'power', 'influence', 'agency'],
        'virtue': ['virtue', 'excellence', 'good', 'noble', 'character'],
        'acceptance': ['accept', 'endure', 'bear', 'fate', 'fortune'],
        'reason': ['reason', 'rational', 'logic', 'understand', 'wisdom'],
        'nature': ['nature', 'natural', 'universe', 'cosmos'],
        'duty': ['duty', 'obligation', 'ought', 'must', 'should'],
        'death': ['death', 'mortality', 'die', 'mortal', 'perish'],
        'time': ['time', 'moment', 'present', 'now', 'today'],
        'anger': ['anger', 'rage', 'fury', 'wrath', 'irritation'],
        'fear': ['fear', 'anxiety', 'worry', 'dread', 'afraid'],
        'pleasure': ['pleasure', 'pain', 'suffering', 'comfort'],
        'simplicity': ['simple', 'plain', 'essential', 'basic'],
        'action': ['action', 'act', 'do', 'work', 'practice'],
        'perception': ['perception', 'view', 'see', 'perspective', 'opinion'],
        'brotherhood': ['brother', 'fellow', 'humanity', 'common', 'share']
    }
    
    def __init__(self, input_dir: str, output_dir: str):
        """
        Initialize metadata extractor.
        
        Args:
            input_dir: Directory with structured JSON
            output_dir: Directory for enriched JSON
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load spaCy if available
        self.nlp = None
        try:
            import spacy
            try:
                self.nlp = spacy.load('en_core_web_sm')
                logger.info("✓ Loaded spaCy model")
            except OSError:
                logger.warning("spaCy model not found. Download with:")
                logger.warning("  python -m spacy download en_core_web_sm")
        except ImportError:
            logger.warning("spaCy not installed. Install with: pip install spacy")
        
        logger.info("Metadata extractor initialized")
    
    def extract_keywords_tfidf(self, texts: List[str], top_n: int = 5) -> List[List[str]]:
        """
        Extract keywords using TF-IDF.
        
        TF-IDF finds words that are:
        - Frequent in THIS document (TF)
        - Rare across ALL documents (IDF)
        = Important to THIS document
        """
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            
            vectorizer = TfidfVectorizer(
                max_features=top_n,
                stop_words='english',
                ngram_range=(1, 2),  # Unigrams and bigrams
                min_df=1
            )
            
            # Fit on all texts
            tfidf_matrix = vectorizer.fit_transform(texts)
            feature_names = vectorizer.get_feature_names_out()
            
            # Get top keywords for each text
            keywords_list = []
            for i in range(len(texts)):
                # Get TF-IDF scores for this document
                scores = tfidf_matrix[i].toarray()[0]
                
                # Get top indices
                top_indices = scores.argsort()[-top_n:][::-1]
                
                # Get keywords
                keywords = [feature_names[idx] for idx in top_indices if scores[idx] > 0]
                keywords_list.append(keywords)
            
            logger.debug(f"Extracted keywords for {len(texts)} texts")
            return keywords_list
            
        except ImportError:
            logger.warning("scikit-learn not installed for TF-IDF")
            return [[] for _ in texts]
    
    def extract_themes(self, text: str) -> List[str]:
        """
        Extract Stoic themes from text.
        
        Uses keyword matching with domain knowledge.
        """
        text_lower = text.lower()
        found_themes = []
        
        for theme, keywords in self.STOIC_THEMES.items():
            # Check if any theme keywords appear in text
            if any(keyword in text_lower for keyword in keywords):
                found_themes.append(theme)
        
        return found_themes[:5]  # Top 5 themes
    
    def extract_entities(self, text: str) -> List[str]:
        """
        Extract named entities using spaCy.
        
        Finds: People, places, organizations, etc.
        """
        if not self.nlp:
            return []
        
        try:
            doc = self.nlp(text[:1000])  # Limit to first 1000 chars for speed
            entities = [ent.text for ent in doc.ents]
            
            # Deduplicate while preserving order
            seen = set()
            unique_entities = []
            for ent in entities:
                if ent.lower() not in seen:
                    seen.add(ent.lower())
                    unique_entities.append(ent)
            
            return unique_entities[:5]  # Top 5 entities
            
        except Exception as e:
            logger.warning(f"Entity extraction failed: {e}")
            return []
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Analyze sentiment/tone using TextBlob.
        
        Returns polarity (-1 to 1) and subjectivity (0 to 1).
        """
        try:
            from textblob import TextBlob
            
            blob = TextBlob(text[:500])  # Analyze first 500 chars
            
            return {
                'polarity': round(blob.sentiment.polarity, 2),
                'subjectivity': round(blob.sentiment.subjectivity, 2),
                'tone': self._classify_tone(blob.sentiment.polarity)
            }
            
        except ImportError:
            logger.warning("TextBlob not installed for sentiment analysis")
            return {'polarity': 0, 'subjectivity': 0.5, 'tone': 'neutral'}
    
    def _classify_tone(self, polarity: float) -> str:
        """Classify tone from polarity."""
        if polarity > 0.3:
            return 'encouraging'
        elif polarity < -0.3:
            return 'stern'
        else:
            return 'instructive'
    
    def categorize_length(self, text: str) -> str:
        """Categorize passage length."""
        char_count = len(text)
        
        if char_count < 100:
            return 'brief'
        elif char_count < 300:
            return 'medium'
        else:
            return 'detailed'
    
    def estimate_difficulty(self, text: str) -> str:
        """
        Estimate reading difficulty.
        
        Simple heuristic based on:
        - Average word length
        - Average sentence length
        """
        words = text.split()
        if not words:
            return 'medium'
        
        avg_word_length = sum(len(w) for w in words) / len(words)
        
        sentences = re.split(r'[.!?]+', text)
        sentences = [s for s in sentences if s.strip()]
        avg_sentence_length = len(words) / len(sentences) if sentences else 0
        
        # Simple classification
        if avg_word_length > 6 or avg_sentence_length > 25:
            return 'advanced'
        elif avg_word_length < 4.5 and avg_sentence_length < 15:
            return 'beginner'
        else:
            return 'intermediate'
    
    def extract_metadata_for_passage(self, passage: Dict, all_texts: List[str] = None) -> Dict:
        """
        Extract all metadata for a single passage.
        
        Args:
            passage: Passage dict with 'text' field
            all_texts: All texts (for TF-IDF context)
        """
        text = passage['text']
        
        # Extract themes
        themes = self.extract_themes(text)
        
        # Extract entities
        entities = self.extract_entities(text)
        
        # Analyze sentiment
        sentiment = self.analyze_sentiment(text)
        
        # Categorize length
        length = self.categorize_length(text)
        
        # Estimate difficulty
        difficulty = self.estimate_difficulty(text)
        
        # Add metadata to passage
        enriched = passage.copy()
        enriched.update({
            'themes': themes,
            'entities': entities,
            'sentiment': sentiment,
            'length': length,
            'difficulty': difficulty,
            'word_count': len(text.split()),
            'sentence_count': len(re.split(r'[.!?]+', text))
        })
        
        return enriched
    
    def extract_all(self) -> List[Dict]:
        """Extract metadata for all structured passages."""
        logger.info(f"Loading structured passages from: {self.input_dir}")
        
        # Load structured data
        input_file = self.input_dir / "structured_passages.json"
        if not input_file.exists():
            logger.error(f"Structured passages not found: {input_file}")
            return []
        
        passages = json.loads(input_file.read_text())
        logger.info(f"Loaded {len(passages)} passages")
        
        # Extract keywords using TF-IDF (needs all texts for context)
        logger.info("Extracting keywords with TF-IDF...")
        all_texts = [p['text'] for p in passages]
        keywords_list = self.extract_keywords_tfidf(all_texts)
        
        # Extract other metadata for each passage
        logger.info("Extracting themes, entities, sentiment...")
        enriched_passages = []
        
        for i, passage in enumerate(passages):
            enriched = self.extract_metadata_for_passage(passage)
            
            # Add TF-IDF keywords
            enriched['keywords'] = keywords_list[i]
            
            enriched_passages.append(enriched)
            
            if (i + 1) % 50 == 0:
                logger.info(f"  Processed {i + 1}/{len(passages)} passages")
        
        # Save enriched data
        output_file = self.output_dir / "enriched_passages.json"
        output_file.write_text(json.dumps(enriched_passages, indent=2, ensure_ascii=False))
        
        logger.info(f"✓ Enriched {len(enriched_passages)} passages")
        logger.info(f"✓ Saved to: {output_file}")
        
        # Generate statistics
        self._generate_stats(enriched_passages)
        
        return enriched_passages
    
    def _generate_stats(self, passages: List[Dict]):
        """Generate metadata statistics."""
        stats = {
            'total_passages': len(passages),
            'theme_distribution': Counter(),
            'length_distribution': Counter(),
            'difficulty_distribution': Counter(),
            'tone_distribution': Counter(),
            'avg_themes_per_passage': 0,
            'avg_keywords_per_passage': 0
        }
        
        for passage in passages:
            # Count themes
            for theme in passage.get('themes', []):
                stats['theme_distribution'][theme] += 1
            
            # Count categories
            stats['length_distribution'][passage.get('length', 'unknown')] += 1
            stats['difficulty_distribution'][passage.get('difficulty', 'unknown')] += 1
            stats['tone_distribution'][passage.get('sentiment', {}).get('tone', 'unknown')] += 1
        
        # Calculate averages
        stats['avg_themes_per_passage'] = sum(len(p.get('themes', [])) for p in passages) / len(passages)
        stats['avg_keywords_per_passage'] = sum(len(p.get('keywords', [])) for p in passages) / len(passages)
        
        # Convert Counter to dict for JSON
        stats['theme_distribution'] = dict(stats['theme_distribution'].most_common(15))
        stats['length_distribution'] = dict(stats['length_distribution'])
        stats['difficulty_distribution'] = dict(stats['difficulty_distribution'])
        stats['tone_distribution'] = dict(stats['tone_distribution'])
        
        # Save stats
        stats_file = self.output_dir / "metadata_stats.json"
        stats_file.write_text(json.dumps(stats, indent=2))
        
        logger.info("✓ Generated metadata statistics")


def main():
    """Main entry point."""
    print("=" * 80)
    print("STEP 5: METADATA EXTRACTION")
    print("=" * 80)
    print()
    
    extractor = MetadataExtractor(
        input_dir="/tmp/marcus-cognitive-ai/data/structured",
        output_dir="/tmp/marcus-cognitive-ai/data/enriched"
    )
    
    passages = extractor.extract_all()
    
    print("\nMetadata extraction complete!")
    print(f"  Enriched: {len(passages)} passages")
    
    if passages:
        sample = passages[0]
        print("\nSample metadata:")
        print(f"  Themes: {sample.get('themes', [])}")
        print(f"  Keywords: {sample.get('keywords', [])}")
        print(f"  Length: {sample.get('length')}")
        print(f"  Difficulty: {sample.get('difficulty')}")
        print(f"  Tone: {sample.get('sentiment', {}).get('tone')}")
    print()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()

