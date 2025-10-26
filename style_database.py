"""
Database Service for Style Analysis

This module handles all database operations related to style profiles,
writing samples, and style analysis results.

Author: AI Assistant
Version: 1.0
"""

import uuid
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime
from supabase import create_client, Client
import config
from style_analyzer import StyleAnalyzer, StyleCharacteristics

class StyleDatabaseService:
    """
    Service class for handling style-related database operations
    """
    
    def __init__(self, supabase_client: Client = None):
        """Initialize the database service"""
        self.supabase = supabase_client
        self.analyzer = StyleAnalyzer()
        
        # If no client provided, try to create one
        if not self.supabase:
            try:
                self.supabase = create_client(
                    supabase_url=config.SUPABASE_URL,
                    supabase_key=config.SUPABASE_ANON_KEY
                )
                print("Style database service connected to Supabase")
            except Exception as e:
                print(f"Warning: Style database connection failed: {e}")
                self.supabase = None
    
    def create_style_profile(self, user_id: str, samples: List[Dict[str, Any]], 
                           profile_name: str = "Default Style", industry: str = None) -> Dict[str, Any]:
        """
        Create a new style profile from writing samples
        
        Args:
            user_id: User identifier
            samples: List of writing samples
            profile_name: Name for the style profile
            industry: User's industry
            
        Returns:
            Dictionary containing the created profile data
        """
        if not self.supabase:
            raise Exception("Database connection not available")
        
        # Analyze samples using the style analyzer
        profile_data = self.analyzer.create_style_profile(user_id, samples, profile_name, industry)
        
        # Deactivate existing active profile
        self._deactivate_existing_profile(user_id)
        
        # Create new style profile
        style_profile = {
            'user_id': user_id,
            'profile_name': profile_name,
            'style_characteristics': profile_data['style_characteristics'],
            'writing_samples': profile_data['writing_samples'],
            'industry': industry,
            'experience_level': 'intermediate',  # Default, can be updated
            'analysis_confidence': profile_data['analysis_confidence'],
            'is_active': True,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        # Insert into database
        result = self.supabase.table('user_style_profiles').insert(style_profile).execute()
        
        if result.data:
            profile_id = result.data[0]['id']
            
            # Store individual writing samples
            self._store_writing_samples(profile_id, user_id, samples)
            
            # Store analysis results
            self._store_analysis_results(profile_id, user_id, profile_data['style_characteristics'], 
                                       profile_data['analysis_confidence'])
            
            return {
                'profile_id': profile_id,
                'user_id': user_id,
                'profile_name': profile_name,
                'style_characteristics': profile_data['style_characteristics'],
                'analysis_confidence': profile_data['analysis_confidence'],
                'sample_count': len(samples),
                'created_at': style_profile['created_at']
            }
        
        raise Exception("Failed to create style profile")
    
    def get_user_style_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get the active style profile for a user
        
        Args:
            user_id: User identifier
            
        Returns:
            Style profile data or None if not found
        """
        if not self.supabase:
            return None
        
        try:
            result = self.supabase.table('user_style_profiles')\
                .select('*')\
                .eq('user_id', user_id)\
                .eq('is_active', True)\
                .execute()
            
            if result.data:
                return result.data[0]
            return None
        except Exception as e:
            print(f"Error fetching style profile: {e}")
            return None
    
    def update_style_profile(self, profile_id: int, updates: Dict[str, Any]) -> bool:
        """
        Update an existing style profile
        
        Args:
            profile_id: Profile ID to update
            updates: Dictionary of fields to update
            
        Returns:
            True if successful, False otherwise
        """
        if not self.supabase:
            return False
        
        try:
            updates['updated_at'] = datetime.now().isoformat()
            result = self.supabase.table('user_style_profiles')\
                .update(updates)\
                .eq('id', profile_id)\
                .execute()
            
            return len(result.data) > 0
        except Exception as e:
            print(f"Error updating style profile: {e}")
            return False
    
    def add_writing_sample(self, user_id: str, content: str, content_type: str = 'other', 
                          title: str = None, context: str = None) -> bool:
        """
        Add a new writing sample to the user's active style profile
        
        Args:
            user_id: User identifier
            content: Writing sample content
            content_type: Type of content (linkedin_post, email, etc.)
            title: Optional title for the sample
            context: Optional context about the sample
            
        Returns:
            True if successful, False otherwise
        """
        if not self.supabase:
            return False
        
        # Get active profile
        profile = self.get_user_style_profile(user_id)
        if not profile:
            return False
        
        # Create sample data
        sample_data = {
            'sample_id': str(uuid.uuid4()),
            'user_id': user_id,
            'style_profile_id': profile['id'],
            'content': content,
            'content_type': content_type,
            'word_count': len(content.split()),
            'title': title,
            'context': context,
            'is_public': False,
            'is_analyzed': False,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        try:
            # Insert sample
            result = self.supabase.table('writing_samples').insert(sample_data).execute()
            
            if result.data:
                # Re-analyze the profile with the new sample
                self._reanalyze_profile(profile['id'], user_id)
                return True
            
            return False
        except Exception as e:
            print(f"Error adding writing sample: {e}")
            return False
    
    def get_style_templates(self, category: str = None, industry: str = None) -> List[Dict[str, Any]]:
        """
        Get available style templates
        
        Args:
            category: Filter by category
            industry: Filter by industry
            
        Returns:
            List of style templates
        """
        if not self.supabase:
            return []
        
        try:
            query = self.supabase.table('style_templates').select('*').eq('is_public', True)
            
            if category:
                query = query.eq('category', category)
            if industry:
                query = query.eq('industry', industry)
            
            result = query.order('is_featured', desc=True).order('rating_avg', desc=True).execute()
            return result.data or []
        except Exception as e:
            print(f"Error fetching style templates: {e}")
            return []
    
    def create_profile_from_template(self, user_id: str, template_id: str, 
                                   profile_name: str = None) -> Optional[Dict[str, Any]]:
        """
        Create a style profile from a template
        
        Args:
            user_id: User identifier
            template_id: Template ID to use
            profile_name: Custom name for the profile
            
        Returns:
            Created profile data or None if failed
        """
        if not self.supabase:
            return None
        
        try:
            # Get template data
            template_result = self.supabase.table('style_templates')\
                .select('*')\
                .eq('template_id', template_id)\
                .eq('is_public', True)\
                .execute()
            
            if not template_result.data:
                return None
            
            template = template_result.data[0]
            
            # Deactivate existing profile
            self._deactivate_existing_profile(user_id)
            
            # Create new profile from template
            profile_data = {
                'user_id': user_id,
                'profile_name': profile_name or template['template_name'],
                'style_characteristics': template['style_characteristics'],
                'writing_samples': [],
                'industry': template['industry'],
                'experience_level': 'intermediate',
                'analysis_confidence': 0.8,  # High confidence for templates
                'is_active': True,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            # Insert profile
            result = self.supabase.table('user_style_profiles').insert(profile_data).execute()
            
            if result.data:
                profile_id = result.data[0]['id']
                
                # Update template usage count
                self.supabase.table('style_templates')\
                    .update({'usage_count': template['usage_count'] + 1})\
                    .eq('template_id', template_id)\
                    .execute()
                
                return {
                    'profile_id': profile_id,
                    'user_id': user_id,
                    'profile_name': profile_data['profile_name'],
                    'style_characteristics': template['style_characteristics'],
                    'analysis_confidence': 0.8,
                    'sample_count': 0,
                    'created_at': profile_data['created_at']
                }
            
            return None
        except Exception as e:
            print(f"Error creating profile from template: {e}")
            return None
    
    def get_user_writing_samples(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get user's writing samples
        
        Args:
            user_id: User identifier
            limit: Maximum number of samples to return
            
        Returns:
            List of writing samples
        """
        if not self.supabase:
            return []
        
        try:
            result = self.supabase.table('writing_samples')\
                .select('*')\
                .eq('user_id', user_id)\
                .order('created_at', desc=True)\
                .limit(limit)\
                .execute()
            
            return result.data or []
        except Exception as e:
            print(f"Error fetching writing samples: {e}")
            return []
    
    def track_style_usage(self, user_id: str, post_id: str, style_profile_id: int, 
                         generation_parameters: Dict[str, Any], style_confidence: float = 0.0) -> bool:
        """
        Track usage of a style profile in post generation
        
        Args:
            user_id: User identifier
            post_id: Generated post ID
            style_profile_id: Style profile ID used
            generation_parameters: Parameters used in generation
            style_confidence: Confidence in style match
            
        Returns:
            True if successful, False otherwise
        """
        if not self.supabase:
            return False
        
        try:
            usage_data = {
                'user_id': user_id,
                'style_profile_id': style_profile_id,
                'post_id': post_id,
                'generation_parameters': generation_parameters,
                'style_confidence': style_confidence,
                'created_at': datetime.now().isoformat()
            }
            
            result = self.supabase.table('style_usage_tracking').insert(usage_data).execute()
            return len(result.data) > 0
        except Exception as e:
            print(f"Error tracking style usage: {e}")
            return False
    
    def _deactivate_existing_profile(self, user_id: str) -> None:
        """Deactivate existing active profile for user"""
        if not self.supabase:
            return
        
        try:
            self.supabase.table('user_style_profiles')\
                .update({'is_active': False})\
                .eq('user_id', user_id)\
                .eq('is_active', True)\
                .execute()
        except Exception as e:
            print(f"Error deactivating existing profile: {e}")
    
    def _store_writing_samples(self, profile_id: int, user_id: str, samples: List[Dict[str, Any]]) -> None:
        """Store individual writing samples"""
        if not self.supabase:
            return
        
        try:
            sample_records = []
            for sample in samples:
                sample_record = {
                    'sample_id': str(uuid.uuid4()),
                    'user_id': user_id,
                    'style_profile_id': profile_id,
                    'content': sample['content'],
                    'content_type': sample.get('content_type', 'other'),
                    'word_count': len(sample['content'].split()),
                    'is_public': False,
                    'is_analyzed': True,
                    'created_at': datetime.now().isoformat(),
                    'updated_at': datetime.now().isoformat()
                }
                sample_records.append(sample_record)
            
            self.supabase.table('writing_samples').insert(sample_records).execute()
        except Exception as e:
            print(f"Error storing writing samples: {e}")
    
    def _store_analysis_results(self, profile_id: int, user_id: str, 
                              characteristics: Dict[str, Any], confidence: float) -> None:
        """Store analysis results"""
        if not self.supabase:
            return
        
        try:
            analysis_data = {
                'user_id': user_id,
                'style_profile_id': profile_id,
                'analysis_type': 'comprehensive',
                'analysis_results': characteristics,
                'confidence_score': confidence,
                'sample_count': 1,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            self.supabase.table('style_analysis_results').insert(analysis_data).execute()
        except Exception as e:
            print(f"Error storing analysis results: {e}")
    
    def _reanalyze_profile(self, profile_id: int, user_id: str) -> None:
        """Re-analyze a profile with updated samples"""
        if not self.supabase:
            return
        
        try:
            # Get all samples for the profile
            samples_result = self.supabase.table('writing_samples')\
                .select('*')\
                .eq('style_profile_id', profile_id)\
                .execute()
            
            if not samples_result.data:
                return
            
            # Convert to analyzer format
            samples = []
            for sample in samples_result.data:
                samples.append({
                    'content': sample['content'],
                    'content_type': sample['content_type']
                })
            
            # Re-analyze
            characteristics, confidence = self.analyzer.analyze_writing_samples(samples)
            
            # Update profile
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
            
            # Update profile
            self.supabase.table('user_style_profiles')\
                .update({
                    'style_characteristics': style_dict,
                    'analysis_confidence': round(confidence, 3),
                    'last_analyzed_at': datetime.now().isoformat(),
                    'updated_at': datetime.now().isoformat()
                })\
                .eq('id', profile_id)\
                .execute()
            
            # Update analysis results
            self.supabase.table('style_analysis_results')\
                .update({
                    'analysis_results': style_dict,
                    'confidence_score': round(confidence, 3),
                    'sample_count': len(samples),
                    'updated_at': datetime.now().isoformat()
                })\
                .eq('style_profile_id', profile_id)\
                .eq('analysis_type', 'comprehensive')\
                .execute()
            
        except Exception as e:
            print(f"Error reanalyzing profile: {e}")

# Example usage
if __name__ == "__main__":
    # Initialize database service
    db_service = StyleDatabaseService()
    
    # Example: Create a style profile
    samples = [
        {
            'content': 'Just had an amazing breakthrough in our project! The team worked incredibly hard and we finally cracked the code. What a feeling! [START] #TeamWork #Success #Innovation',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'I believe that continuous learning is the key to professional growth. In my experience, those who invest in their skills and knowledge consistently outperform their peers. What strategies do you use for personal development?',
            'content_type': 'linkedin_post'
        }
    ]
    
    # Create profile
    profile = db_service.create_style_profile('test_user', samples, 'My Professional Style', 'technology')
    print("Profile created:", profile)
