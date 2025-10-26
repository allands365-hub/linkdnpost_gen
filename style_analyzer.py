"""
Style Analysis Engine for LinkedIn Post Generator

This module provides comprehensive writing style analysis capabilities including:
- Tone and sentiment analysis
- Sentence structure analysis
- Vocabulary complexity assessment
- Punctuation and formatting patterns
- Style characteristic extraction
- Confidence scoring

Author: AI Assistant
Version: 1.0
"""

import re
import json
import uuid
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from collections import Counter
import math
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.tag import pos_tag
import spacy
from textstat import flesch_reading_ease, flesch_kincaid_grade

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('vader_lexicon')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    print("Downloading required NLTK data...")
    nltk.download('punkt', quiet=True)
    nltk.download('vader_lexicon', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)

@dataclass
class StyleCharacteristics:
    """Data class for storing analyzed style characteristics"""
    tone: str
    formality_level: float
    sentence_length_avg: float
    vocabulary_complexity: float
    emoji_usage: float
    punctuation_style: str
    paragraph_structure: str
    call_to_action_style: str
    sentiment_polarity: float
    sentiment_subjectivity: float
    readability_score: float
    word_count_avg: float
    hashtag_usage: float
    question_usage: float
    exclamation_usage: float
    bullet_point_usage: float
    paragraph_count_avg: float
    technical_terms_ratio: float
    personal_pronouns_ratio: float
    passive_voice_ratio: float

class StyleAnalyzer:
    """
    Main class for analyzing writing style from text samples
    """
    
    def __init__(self):
        """Initialize the style analyzer with required models"""
        self.sia = SentimentIntensityAnalyzer()
        self.stop_words = set(stopwords.words('english'))
        
        # Try to load spaCy model, fallback to basic processing if not available
        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.use_spacy = True
        except OSError:
            print("Warning: spaCy model not found. Using basic NLTK processing.")
            self.nlp = None
            self.use_spacy = False
        
        # Technical terms dictionary (can be expanded)
        self.technical_terms = {
            'technology', 'software', 'development', 'programming', 'coding', 'algorithm',
            'database', 'framework', 'API', 'cloud', 'AI', 'machine learning', 'data',
            'analytics', 'business', 'strategy', 'management', 'leadership', 'innovation',
            'startup', 'entrepreneur', 'marketing', 'sales', 'finance', 'consulting'
        }
        
        # Personal pronouns
        self.personal_pronouns = {'i', 'me', 'my', 'mine', 'myself', 'we', 'us', 'our', 'ours', 'ourselves'}
    
    def analyze_writing_samples(self, samples: List[Dict[str, Any]]) -> Tuple[StyleCharacteristics, float]:
        """
        Analyze a list of writing samples and return style characteristics
        
        Args:
            samples: List of writing samples with 'content' and 'content_type' keys
            
        Returns:
            Tuple of (StyleCharacteristics, confidence_score)
        """
        if not samples:
            raise ValueError("No writing samples provided")
        
        # Extract text content from samples
        texts = [sample['content'] for sample in samples if sample.get('content')]
        
        if not texts:
            raise ValueError("No valid text content found in samples")
        
        # Analyze each text
        text_analyses = []
        for text in texts:
            analysis = self._analyze_single_text(text)
            text_analyses.append(analysis)
        
        # Aggregate results
        aggregated_characteristics = self._aggregate_analyses(text_analyses)
        
        # Calculate confidence score
        confidence = self._calculate_confidence(text_analyses, len(samples))
        
        return aggregated_characteristics, confidence
    
    def _analyze_single_text(self, text: str) -> Dict[str, Any]:
        """Analyze a single text and return analysis results"""
        
        # Basic text preprocessing
        cleaned_text = self._clean_text(text)
        sentences = sent_tokenize(cleaned_text)
        words = word_tokenize(cleaned_text.lower())
        
        # Remove stop words for certain analyses
        content_words = [word for word in words if word.isalpha() and word not in self.stop_words]
        
        analysis = {
            # Basic metrics
            'word_count': len(words),
            'sentence_count': len(sentences),
            'paragraph_count': len([p for p in text.split('\n\n') if p.strip()]),
            
            # Sentence analysis
            'sentence_lengths': [len(word_tokenize(sent)) for sent in sentences],
            'avg_sentence_length': sum(len(word_tokenize(sent)) for sent in sentences) / len(sentences) if sentences else 0,
            
            # Vocabulary analysis
            'unique_words': len(set(content_words)),
            'total_content_words': len(content_words),
            'vocabulary_richness': len(set(content_words)) / len(content_words) if content_words else 0,
            
            # Punctuation analysis
            'question_marks': text.count('?'),
            'exclamation_marks': text.count('!'),
            'periods': text.count('.'),
            'commas': text.count(','),
            'semicolons': text.count(';'),
            'colons': text.count(':'),
            'dashes': text.count('-') + text.count('—'),
            
            # Special characters
            'emojis': len(re.findall(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\U00002600-\U000026FF\U00002700-\U000027BF]', text)),
            'hashtags': len(re.findall(r'#\w+', text)),
            'mentions': len(re.findall(r'@\w+', text)),
            'bullet_points': len(re.findall(r'^[\s]*[•\-\*\+]\s', text, re.MULTILINE)),
            
            # Sentiment analysis
            'sentiment_scores': self.sia.polarity_scores(cleaned_text),
            
            # Readability
            'flesch_score': flesch_reading_ease(cleaned_text) if cleaned_text else 0,
            'flesch_kincaid': flesch_kincaid_grade(cleaned_text) if cleaned_text else 0,
        }
        
        # Advanced analysis with spaCy if available
        if self.use_spacy and self.nlp:
            doc = self.nlp(cleaned_text)
            analysis.update(self._spacy_analysis(doc))
        else:
            # Basic analysis without spaCy
            analysis.update(self._basic_analysis(words, sentences))
        
        return analysis
    
    def _spacy_analysis(self, doc) -> Dict[str, Any]:
        """Perform advanced analysis using spaCy"""
        analysis = {
            'technical_terms': 0,
            'personal_pronouns': 0,
            'passive_voice': 0,
            'pos_tags': Counter([token.pos_ for token in doc]),
            'entities': len(doc.ents),
            'noun_phrases': len(list(doc.noun_chunks)),
        }
        
        # Count technical terms
        for token in doc:
            if token.lemma_.lower() in self.technical_terms:
                analysis['technical_terms'] += 1
            
            if token.lemma_.lower() in self.personal_pronouns:
                analysis['personal_pronouns'] += 1
        
        # Detect passive voice (simplified)
        for token in doc:
            if token.dep_ == "auxpass":
                analysis['passive_voice'] += 1
        
        return analysis
    
    def _basic_analysis(self, words: List[str], sentences: List[str]) -> Dict[str, Any]:
        """Perform basic analysis without spaCy"""
        # Count technical terms
        technical_count = sum(1 for word in words if word.lower() in self.technical_terms)
        
        # Count personal pronouns
        personal_pronoun_count = sum(1 for word in words if word.lower() in self.personal_pronouns)
        
        # Basic POS tagging with NLTK
        pos_tags = pos_tag(words)
        pos_counter = Counter([tag for word, tag in pos_tags])
        
        return {
            'technical_terms': technical_count,
            'personal_pronouns': personal_pronoun_count,
            'passive_voice': 0,  # Simplified without spaCy
            'pos_tags': pos_counter,
            'entities': 0,
            'noun_phrases': 0,
        }
    
    def _clean_text(self, text: str) -> str:
        """Clean text for analysis"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        return text
    
    def _aggregate_analyses(self, analyses: List[Dict[str, Any]]) -> StyleCharacteristics:
        """Aggregate multiple text analyses into style characteristics"""
        
        # Calculate averages and ratios
        avg_word_count = sum(a['word_count'] for a in analyses) / len(analyses)
        avg_sentence_length = sum(a['avg_sentence_length'] for a in analyses) / len(analyses)
        avg_paragraph_count = sum(a['paragraph_count'] for a in analyses) / len(analyses)
        avg_vocabulary_richness = sum(a['vocabulary_richness'] for a in analyses) / len(analyses)
        avg_flesch_score = sum(a['flesch_score'] for a in analyses) / len(analyses)
        
        # Calculate ratios
        total_words = sum(a['word_count'] for a in analyses)
        total_emojis = sum(a['emojis'] for a in analyses)
        total_hashtags = sum(a['hashtags'] for a in analyses)
        total_questions = sum(a['question_marks'] for a in analyses)
        total_exclamations = sum(a['exclamation_marks'] for a in analyses)
        total_bullet_points = sum(a['bullet_points'] for a in analyses)
        total_technical_terms = sum(a['technical_terms'] for a in analyses)
        total_personal_pronouns = sum(a['personal_pronouns'] for a in analyses)
        total_passive_voice = sum(a['passive_voice'] for a in analyses)
        
        # Calculate sentiment averages
        avg_sentiment = {
            'compound': sum(a['sentiment_scores']['compound'] for a in analyses) / len(analyses),
            'pos': sum(a['sentiment_scores']['pos'] for a in analyses) / len(analyses),
            'neu': sum(a['sentiment_scores']['neu'] for a in analyses) / len(analyses),
            'neg': sum(a['sentiment_scores']['neg'] for a in analyses) / len(analyses),
        }
        
        # Determine style characteristics
        tone = self._determine_tone(avg_sentiment, avg_sentence_length, avg_vocabulary_richness)
        formality_level = self._calculate_formality_level(avg_sentiment, avg_sentence_length, avg_vocabulary_richness, total_personal_pronouns, total_words)
        punctuation_style = self._determine_punctuation_style(total_questions, total_exclamations, total_words)
        paragraph_structure = self._determine_paragraph_structure(avg_paragraph_count, total_bullet_points, len(analyses))
        call_to_action_style = self._determine_call_to_action_style(total_questions, total_exclamations, total_words)
        
        return StyleCharacteristics(
            tone=tone,
            formality_level=formality_level,
            sentence_length_avg=avg_sentence_length,
            vocabulary_complexity=avg_vocabulary_richness,
            emoji_usage=total_emojis / total_words if total_words > 0 else 0,
            punctuation_style=punctuation_style,
            paragraph_structure=paragraph_structure,
            call_to_action_style=call_to_action_style,
            sentiment_polarity=avg_sentiment['compound'],
            sentiment_subjectivity=1 - avg_sentiment['neu'],  # Higher subjectivity = less neutral
            readability_score=avg_flesch_score,
            word_count_avg=avg_word_count,
            hashtag_usage=total_hashtags / total_words if total_words > 0 else 0.0,
            question_usage=total_questions / total_words if total_words > 0 else 0.0,
            exclamation_usage=total_exclamations / total_words if total_words > 0 else 0.0,
            bullet_point_usage=total_bullet_points / len(analyses) if len(analyses) > 0 else 0.0,
            paragraph_count_avg=avg_paragraph_count,
            technical_terms_ratio=total_technical_terms / total_words if total_words > 0 else 0.0,
            personal_pronouns_ratio=total_personal_pronouns / total_words if total_words > 0 else 0.0,
            passive_voice_ratio=total_passive_voice / total_words if total_words > 0 else 0.0,
        )
    
    def _determine_tone(self, sentiment: Dict[str, float], avg_sentence_length: float, vocabulary_richness: float) -> str:
        """Determine the overall tone based on sentiment and style metrics"""
        compound = sentiment['compound']
        
        if compound > 0.1:
            if avg_sentence_length > 15 and vocabulary_richness > 0.6:
                return "analytical"
            elif avg_sentence_length < 12 and vocabulary_richness < 0.5:
                return "casual"
            else:
                return "enthusiastic"
        elif compound < -0.1:
            return "serious"
        else:
            if avg_sentence_length > 15 and vocabulary_richness > 0.6:
                return "professional"
            else:
                return "neutral"
    
    def _calculate_formality_level(self, sentiment: Dict[str, float], avg_sentence_length: float, 
                                 vocabulary_richness: float, personal_pronouns: int, total_words: int) -> float:
        """Calculate formality level (0.0 = very casual, 1.0 = very formal)"""
        formality = 0.5  # Start with neutral
        
        # Sentence length factor (longer = more formal)
        if avg_sentence_length > 20:
            formality += 0.2
        elif avg_sentence_length < 10:
            formality -= 0.2
        
        # Vocabulary richness factor
        if vocabulary_richness > 0.7:
            formality += 0.2
        elif vocabulary_richness < 0.4:
            formality -= 0.2
        
        # Personal pronouns factor (more pronouns = less formal)
        pronoun_ratio = personal_pronouns / total_words if total_words > 0 else 0
        if pronoun_ratio > 0.05:
            formality -= 0.2
        elif pronoun_ratio < 0.01:
            formality += 0.1
        
        # Sentiment factor (neutral = more formal)
        if abs(sentiment['compound']) < 0.1:
            formality += 0.1
        
        return max(0.0, min(1.0, formality))
    
    def _determine_punctuation_style(self, questions: int, exclamations: int, total_words: int) -> str:
        """Determine punctuation style based on usage patterns"""
        question_ratio = questions / total_words if total_words > 0 else 0
        exclamation_ratio = exclamations / total_words if total_words > 0 else 0
        
        if exclamation_ratio > 0.01:
            return "energetic"
        elif question_ratio > 0.01:
            return "conversational"
        elif question_ratio > 0.005:
            return "engaging"
        else:
            return "formal"
    
    def _determine_paragraph_structure(self, avg_paragraph_count: float, bullet_points: int, sample_count: int) -> str:
        """Determine paragraph structure style"""
        if bullet_points > sample_count * 0.5:
            return "structured"
        elif avg_paragraph_count > 3:
            return "detailed"
        elif avg_paragraph_count < 2:
            return "concise"
        else:
            return "balanced"
    
    def _determine_call_to_action_style(self, questions: int, exclamations: int, total_words: int) -> str:
        """Determine call-to-action style"""
        question_ratio = questions / total_words if total_words > 0 else 0
        exclamation_ratio = exclamations / total_words if total_words > 0 else 0
        
        if question_ratio > 0.01:
            return "question_based"
        elif exclamation_ratio > 0.01:
            return "inspiring"
        else:
            return "directive"
    
    def _calculate_confidence(self, analyses: List[Dict[str, Any]], sample_count: int) -> float:
        """Calculate confidence score for the analysis"""
        if sample_count == 0:
            return 0.0
        
        # Base confidence on sample count and consistency
        base_confidence = min(0.9, 0.3 + (sample_count * 0.1))
        
        # Check for consistency in key metrics
        if sample_count > 1:
            sentence_lengths = [a['avg_sentence_length'] for a in analyses]
            vocabulary_richness = [a['vocabulary_richness'] for a in analyses]
            
            # Calculate coefficient of variation (lower = more consistent)
            sentence_cv = self._coefficient_of_variation(sentence_lengths)
            vocab_cv = self._coefficient_of_variation(vocabulary_richness)
            
            # Consistency bonus
            consistency_bonus = max(0, 0.2 - (sentence_cv + vocab_cv) / 2)
            base_confidence += consistency_bonus
        
        return min(1.0, base_confidence)
    
    def _coefficient_of_variation(self, values: List[float]) -> float:
        """Calculate coefficient of variation"""
        if not values or len(values) < 2:
            return 0.0
        
        mean_val = sum(values) / len(values)
        if mean_val == 0:
            return 0.0
        
        variance = sum((x - mean_val) ** 2 for x in values) / len(values)
        std_dev = math.sqrt(variance)
        
        return std_dev / mean_val
    
    def create_style_profile(self, user_id: str, samples: List[Dict[str, Any]], 
                           profile_name: str = "Default Style", industry: str = None) -> Dict[str, Any]:
        """
        Create a complete style profile from writing samples
        
        Args:
            user_id: User identifier
            samples: List of writing samples
            profile_name: Name for the style profile
            industry: User's industry
            
        Returns:
            Dictionary containing the style profile data
        """
        # Analyze the samples
        characteristics, confidence = self.analyze_writing_samples(samples)
        
        # Convert characteristics to dictionary
        style_dict = {
            'tone': characteristics.tone,
            'formality_level': round(characteristics.formality_level, 3),
            'sentence_length_avg': round(characteristics.sentence_length_avg, 2),
            'vocabulary_complexity': round(characteristics.vocabulary_complexity, 3),
            'emoji_usage': round(characteristics.emoji_usage, 3),
            'punctuation_style': characteristics.punctuation_style,
            'paragraph_structure': characteristics.paragraph_structure,
            'call_to_action_style': characteristics.call_to_action_style,
            'sentiment_polarity': round(characteristics.sentiment_polarity, 3),
            'sentiment_subjectivity': round(characteristics.sentiment_subjectivity, 3),
            'readability_score': round(characteristics.readability_score, 2),
            'word_count_avg': round(characteristics.word_count_avg, 2),
            'hashtag_usage': round(characteristics.hashtag_usage, 3),
            'question_usage': round(characteristics.question_usage, 3),
            'exclamation_usage': round(characteristics.exclamation_usage, 3),
            'bullet_point_usage': round(characteristics.bullet_point_usage, 3),
            'paragraph_count_avg': round(characteristics.paragraph_count_avg, 2),
            'technical_terms_ratio': round(characteristics.technical_terms_ratio, 3),
            'personal_pronouns_ratio': round(characteristics.personal_pronouns_ratio, 3),
            'passive_voice_ratio': round(characteristics.passive_voice_ratio, 3),
        }
        
        # Create writing samples array for database
        writing_samples = []
        for i, sample in enumerate(samples):
            sample_data = {
                'sample_id': str(uuid.uuid4()),
                'content': sample['content'],
                'content_type': sample.get('content_type', 'other'),
                'word_count': len(word_tokenize(sample['content'])),
                'created_at': sample.get('created_at', '2024-01-01T00:00:00Z')
            }
            writing_samples.append(sample_data)
        
        return {
            'user_id': user_id,
            'profile_name': profile_name,
            'style_characteristics': style_dict,
            'writing_samples': writing_samples,
            'industry': industry,
            'analysis_confidence': round(confidence, 3),
            'sample_count': len(samples)
        }

# Example usage and testing
if __name__ == "__main__":
    # Initialize analyzer
    analyzer = StyleAnalyzer()
    
    # Example writing samples
    samples = [
        {
            'content': 'Just had an amazing breakthrough in our project! The team worked incredibly hard and we finally cracked the code. What a feeling! [START] #TeamWork #Success #Innovation',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'I believe that continuous learning is the key to professional growth. In my experience, those who invest in their skills and knowledge consistently outperform their peers. What strategies do you use for personal development?',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'The implementation of our new system has been challenging but rewarding. We encountered several technical obstacles, but through collaborative problem-solving, we achieved our objectives ahead of schedule.',
            'content_type': 'email'
        }
    ]
    
    # Create style profile
    profile = analyzer.create_style_profile('test_user', samples, 'My Professional Style', 'technology')
    
    print("Style Profile Created:")
    print(json.dumps(profile, indent=2))
