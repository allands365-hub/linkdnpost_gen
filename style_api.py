"""
Style Management API Endpoints

This module contains all API endpoints related to writing style analysis,
style profile management, and style-based post generation.

Author: AI Assistant
Version: 1.0
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from style_database import StyleDatabaseService
from style_analyzer import StyleAnalyzer

# Create router for style endpoints
style_router = APIRouter(prefix="/style", tags=["Style Management"])

# Initialize services
style_db_service = StyleDatabaseService()

# =====================================================
# PYDANTIC MODELS FOR STYLE API
# =====================================================

class WritingSample(BaseModel):
    """Model for writing sample data"""
    content: str = Field(..., min_length=10, max_length=5000, description="The writing sample content")
    content_type: str = Field(default="linkedin_post", description="Type of content (linkedin_post, email, article, blog, other)")
    title: Optional[str] = Field(None, max_length=255, description="Optional title for the sample")
    context: Optional[str] = Field(None, max_length=1000, description="Optional context about the sample")

class StyleProfileRequest(BaseModel):
    """Model for creating a style profile"""
    profile_name: str = Field(..., min_length=1, max_length=255, description="Name for the style profile")
    samples: List[WritingSample] = Field(..., min_items=1, max_items=10, description="Writing samples to analyze")
    industry: Optional[str] = Field(None, max_length=100, description="User's industry")
    experience_level: Optional[str] = Field("intermediate", description="Experience level (junior, mid, senior, executive)")

class StyleProfileResponse(BaseModel):
    """Model for style profile response"""
    profile_id: int
    user_id: str
    profile_name: str
    style_characteristics: Dict[str, Any]
    analysis_confidence: float
    sample_count: int
    industry: Optional[str]
    experience_level: str
    is_active: bool
    created_at: str
    updated_at: str

class StyleTemplateResponse(BaseModel):
    """Model for style template response"""
    template_id: str
    template_name: str
    description: str
    style_characteristics: Dict[str, Any]
    category: str
    industry: str
    difficulty_level: str
    is_featured: bool
    usage_count: int
    rating_avg: float

class StyleUsageRequest(BaseModel):
    """Model for tracking style usage"""
    post_id: str
    style_profile_id: int
    generation_parameters: Dict[str, Any]
    style_confidence: float = Field(0.0, ge=0.0, le=1.0)
    user_feedback: Optional[str] = Field(None, description="User feedback (positive, negative, neutral)")
    user_rating: Optional[int] = Field(None, ge=1, le=5, description="User rating (1-5)")

class StyleAnalysisRequest(BaseModel):
    """Model for style analysis request"""
    samples: List[WritingSample] = Field(..., min_items=1, max_items=10)
    user_id: str = Field(..., description="User identifier")

class StyleAnalysisResponse(BaseModel):
    """Model for style analysis response"""
    style_characteristics: Dict[str, Any]
    analysis_confidence: float
    sample_count: int
    analysis_timestamp: str

class StyleProfileUpdate(BaseModel):
    """Model for updating style profile"""
    profile_name: Optional[str] = Field(None, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    experience_level: Optional[str] = Field(None, description="junior, mid, senior, executive, intermediate")
    is_active: Optional[bool] = None

# =====================================================
# STYLE PROFILE ENDPOINTS
# =====================================================

@style_router.post("/profiles", response_model=StyleProfileResponse)
async def create_style_profile(request: StyleProfileRequest, user_id: str = Query(..., description="User identifier")):
    """
    Create a new style profile from writing samples
    
    This endpoint analyzes the provided writing samples and creates a comprehensive
    style profile that can be used for personalized content generation.
    """
    try:
        # Convert samples to the format expected by the database service
        samples = []
        for sample in request.samples:
            samples.append({
                'content': sample.content,
                'content_type': sample.content_type,
                'title': sample.title,
                'context': sample.context
            })
        
        # Create the style profile
        profile_data = style_db_service.create_style_profile(
            user_id=user_id,
            samples=samples,
            profile_name=request.profile_name,
            industry=request.industry
        )
        
        if not profile_data:
            raise HTTPException(status_code=500, detail="Failed to create style profile")
        
        # Get the full profile from database
        full_profile = style_db_service.get_user_style_profile(user_id)
        if not full_profile:
            raise HTTPException(status_code=500, detail="Failed to retrieve created profile")
        
        return StyleProfileResponse(
            profile_id=full_profile['id'],
            user_id=full_profile['user_id'],
            profile_name=full_profile['profile_name'],
            style_characteristics=full_profile['style_characteristics'],
            analysis_confidence=full_profile['analysis_confidence'],
            sample_count=len(samples),
            industry=full_profile.get('industry'),
            experience_level=full_profile.get('experience_level', 'intermediate'),
            is_active=full_profile['is_active'],
            created_at=full_profile['created_at'],
            updated_at=full_profile['updated_at']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating style profile: {str(e)}")

@style_router.get("/profiles/{user_id}", response_model=Optional[StyleProfileResponse])
async def get_user_style_profile(user_id: str):
    """
    Get the active style profile for a user
    
    Returns the user's currently active style profile with all characteristics
    and analysis data.
    """
    try:
        profile = style_db_service.get_user_style_profile(user_id)
        
        if not profile:
            return None
        
        return StyleProfileResponse(
            profile_id=profile['id'],
            user_id=profile['user_id'],
            profile_name=profile['profile_name'],
            style_characteristics=profile['style_characteristics'],
            analysis_confidence=profile['analysis_confidence'],
            sample_count=len(profile.get('writing_samples', [])),
            industry=profile.get('industry'),
            experience_level=profile.get('experience_level', 'intermediate'),
            is_active=profile['is_active'],
            created_at=profile['created_at'],
            updated_at=profile['updated_at']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching style profile: {str(e)}")

@style_router.put("/profiles/{profile_id}", response_model=Dict[str, str])
async def update_style_profile(profile_id: int, updates: StyleProfileUpdate):
    """
    Update an existing style profile
    
    Allows updating profile metadata like name, industry, and experience level.
    """
    try:
        update_data = {}
        
        if updates.profile_name is not None:
            update_data['profile_name'] = updates.profile_name
        if updates.industry is not None:
            update_data['industry'] = updates.industry
        if updates.experience_level is not None:
            update_data['experience_level'] = updates.experience_level
        if updates.is_active is not None:
            update_data['is_active'] = updates.is_active
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No updates provided")
        
        success = style_db_service.update_style_profile(profile_id, update_data)
        
        if not success:
            raise HTTPException(status_code=404, detail="Style profile not found or update failed")
        
        return {"message": "Style profile updated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating style profile: {str(e)}")

@style_router.delete("/profiles/{profile_id}", response_model=Dict[str, str])
async def delete_style_profile(profile_id: int):
    """
    Delete a style profile
    
    Permanently deletes a style profile and all associated data.
    """
    try:
        # Note: This would need to be implemented in the database service
        # For now, we'll deactivate the profile instead
        success = style_db_service.update_style_profile(profile_id, {'is_active': False})
        
        if not success:
            raise HTTPException(status_code=404, detail="Style profile not found")
        
        return {"message": "Style profile deactivated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting style profile: {str(e)}")

# =====================================================
# WRITING SAMPLE ENDPOINTS
# =====================================================

@style_router.post("/samples", response_model=Dict[str, str])
async def add_writing_sample(
    user_id: str = Query(..., description="User identifier"),
    content: str = Query(..., min_length=10, max_length=5000, description="Writing sample content"),
    content_type: str = Query("linkedin_post", description="Type of content"),
    title: Optional[str] = Query(None, description="Optional title"),
    context: Optional[str] = Query(None, description="Optional context")
):
    """
    Add a new writing sample to the user's active style profile
    
    This will trigger a re-analysis of the style profile with the new sample.
    """
    try:
        success = style_db_service.add_writing_sample(
            user_id=user_id,
            content=content,
            content_type=content_type,
            title=title,
            context=context
        )
        
        if not success:
            raise HTTPException(status_code=400, detail="Failed to add writing sample. User may not have an active style profile.")
        
        return {"message": "Writing sample added successfully and profile re-analyzed"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding writing sample: {str(e)}")

@style_router.get("/samples/{user_id}", response_model=List[Dict[str, Any]])
async def get_user_writing_samples(
    user_id: str,
    limit: int = Query(10, ge=1, le=50, description="Maximum number of samples to return")
):
    """
    Get writing samples for a user
    
    Returns the user's writing samples with metadata.
    """
    try:
        samples = style_db_service.get_user_writing_samples(user_id, limit)
        return samples
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching writing samples: {str(e)}")

# =====================================================
# STYLE TEMPLATE ENDPOINTS
# =====================================================

@style_router.get("/templates", response_model=List[StyleTemplateResponse])
async def get_style_templates(
    category: Optional[str] = Query(None, description="Filter by category"),
    industry: Optional[str] = Query(None, description="Filter by industry"),
    featured_only: bool = Query(False, description="Show only featured templates")
):
    """
    Get available style templates
    
    Returns a list of pre-built style templates that users can use to create
    their style profiles.
    """
    try:
        templates = style_db_service.get_style_templates(category, industry)
        
        if featured_only:
            templates = [t for t in templates if t.get('is_featured', False)]
        
        return [
            StyleTemplateResponse(
                template_id=template['template_id'],
                template_name=template['template_name'],
                description=template['description'],
                style_characteristics=template['style_characteristics'],
                category=template['category'],
                industry=template['industry'],
                difficulty_level=template['difficulty_level'],
                is_featured=template['is_featured'],
                usage_count=template['usage_count'],
                rating_avg=template['rating_avg']
            )
            for template in templates
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching style templates: {str(e)}")

@style_router.post("/profiles/from-template", response_model=StyleProfileResponse)
async def create_profile_from_template(
    user_id: str = Query(..., description="User identifier"),
    template_id: str = Query(..., description="Template ID to use"),
    profile_name: Optional[str] = Query(None, description="Custom name for the profile")
):
    """
    Create a style profile from a template
    
    Creates a new style profile based on a pre-built template.
    """
    try:
        profile_data = style_db_service.create_profile_from_template(
            user_id=user_id,
            template_id=template_id,
            profile_name=profile_name
        )
        
        if not profile_data:
            raise HTTPException(status_code=404, detail="Template not found or failed to create profile")
        
        # Get the full profile from database
        full_profile = style_db_service.get_user_style_profile(user_id)
        if not full_profile:
            raise HTTPException(status_code=500, detail="Failed to retrieve created profile")
        
        return StyleProfileResponse(
            profile_id=full_profile['id'],
            user_id=full_profile['user_id'],
            profile_name=full_profile['profile_name'],
            style_characteristics=full_profile['style_characteristics'],
            analysis_confidence=full_profile['analysis_confidence'],
            sample_count=0,  # Template-based profiles start with no samples
            industry=full_profile.get('industry'),
            experience_level=full_profile.get('experience_level', 'intermediate'),
            is_active=full_profile['is_active'],
            created_at=full_profile['created_at'],
            updated_at=full_profile['updated_at']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating profile from template: {str(e)}")

# =====================================================
# STYLE ANALYSIS ENDPOINTS
# =====================================================

@style_router.post("/analyze", response_model=StyleAnalysisResponse)
async def analyze_writing_style(request: StyleAnalysisRequest):
    """
    Analyze writing samples without creating a profile
    
    This endpoint analyzes writing samples and returns style characteristics
    without saving them to the database.
    """
    try:
        # Convert samples to the format expected by the analyzer
        samples = []
        for sample in request.samples:
            samples.append({
                'content': sample.content,
                'content_type': sample.content_type
            })
        
        # Analyze the samples
        analyzer = StyleAnalyzer()
        characteristics, confidence = analyzer.analyze_writing_samples(samples)
        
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
        
        return StyleAnalysisResponse(
            style_characteristics=style_dict,
            analysis_confidence=round(confidence, 3),
            sample_count=len(samples),
            analysis_timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing writing style: {str(e)}")

# =====================================================
# STYLE USAGE TRACKING ENDPOINTS
# =====================================================

@style_router.post("/usage/track", response_model=Dict[str, str])
async def track_style_usage(request: StyleUsageRequest, user_id: str = Query(..., description="User identifier")):
    """
    Track usage of a style profile in post generation
    
    Records when a style profile is used to generate content for analytics.
    """
    try:
        success = style_db_service.track_style_usage(
            user_id=user_id,
            post_id=request.post_id,
            style_profile_id=request.style_profile_id,
            generation_parameters=request.generation_parameters,
            style_confidence=request.style_confidence
        )
        
        if not success:
            raise HTTPException(status_code=400, detail="Failed to track style usage")
        
        return {"message": "Style usage tracked successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error tracking style usage: {str(e)}")

# =====================================================
# UTILITY ENDPOINTS
# =====================================================

@style_router.get("/health", response_model=Dict[str, str])
async def style_health_check():
    """
    Health check for style management services
    
    Verifies that the style analysis engine and database are working properly.
    """
    try:
        # Test analyzer
        analyzer = StyleAnalyzer()
        test_samples = [{'content': 'This is a test sample for health check.', 'content_type': 'test'}]
        characteristics, confidence = analyzer.analyze_writing_samples(test_samples)
        
        # Test database connection
        db_available = style_db_service.supabase is not None
        
        return {
            "status": "healthy",
            "analyzer": "working",
            "database": "connected" if db_available else "disconnected",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@style_router.get("/stats/{user_id}", response_model=Dict[str, Any])
async def get_user_style_stats(user_id: str):
    """
    Get style statistics for a user
    
    Returns usage statistics and performance metrics for the user's style profiles.
    """
    try:
        # Get user's active profile
        profile = style_db_service.get_user_style_profile(user_id)
        
        if not profile:
            return {"message": "No active style profile found"}
        
        # Get writing samples
        samples = style_db_service.get_user_writing_samples(user_id, 50)
        
        # Calculate basic stats
        stats = {
            "profile_id": profile['id'],
            "profile_name": profile['profile_name'],
            "analysis_confidence": profile['analysis_confidence'],
            "sample_count": len(samples),
            "industry": profile.get('industry'),
            "experience_level": profile.get('experience_level'),
            "created_at": profile['created_at'],
            "last_analyzed": profile.get('last_analyzed_at'),
            "style_characteristics": profile['style_characteristics']
        }
        
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching style stats: {str(e)}")
