"""
Fallback API endpoints for when database is not available

This module provides mock implementations of style management endpoints
for testing and development when the database is not connected.

Author: AI Assistant
Version: 1.0
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
import json

# Create fallback router
fallback_router = APIRouter(prefix="/style", tags=["Style Management (Fallback)"])

# Mock data storage (in-memory)
mock_profiles = {}
mock_samples = {}
mock_templates = [
    {
        "template_id": "professional_executive",
        "template_name": "Executive Professional",
        "description": "Formal, authoritative tone for senior executives",
        "style_characteristics": {
            "tone": "professional",
            "formality_level": 0.9,
            "sentence_length_avg": 18,
            "vocabulary_complexity": 0.8,
            "emoji_usage": 0.1,
            "hashtag_usage": 0.02
        },
        "category": "professional",
        "industry": "general",
        "difficulty_level": "intermediate",
        "is_featured": True,
        "usage_count": 150,
        "rating_avg": 4.5
    },
    {
        "template_id": "casual_tech",
        "template_name": "Casual Tech Professional",
        "description": "Friendly, approachable tone for tech professionals",
        "style_characteristics": {
            "tone": "casual",
            "formality_level": 0.4,
            "sentence_length_avg": 12,
            "vocabulary_complexity": 0.6,
            "emoji_usage": 0.3,
            "hashtag_usage": 0.05
        },
        "category": "casual",
        "industry": "technology",
        "difficulty_level": "intermediate",
        "is_featured": True,
        "usage_count": 200,
        "rating_avg": 4.2
    }
]

# Pydantic models (same as main API)
class WritingSample(BaseModel):
    content: str = Field(..., min_length=10, max_length=5000)
    content_type: str = Field(default="linkedin_post")
    title: Optional[str] = Field(None, max_length=255)
    context: Optional[str] = Field(None, max_length=1000)

class StyleProfileRequest(BaseModel):
    profile_name: str = Field(..., min_length=1, max_length=255)
    samples: List[WritingSample] = Field(..., min_items=1, max_items=10)
    industry: Optional[str] = Field(None, max_length=100)
    experience_level: Optional[str] = Field("intermediate")

class StyleProfileResponse(BaseModel):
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

class StyleAnalysisRequest(BaseModel):
    samples: List[WritingSample] = Field(..., min_items=1, max_items=10)
    user_id: str

class StyleAnalysisResponse(BaseModel):
    style_characteristics: Dict[str, Any]
    analysis_confidence: float
    sample_count: int
    analysis_timestamp: str

def analyze_text_simple(text: str) -> Dict[str, Any]:
    """Simple text analysis without external dependencies"""
    words = text.split()
    sentences = text.split('.')
    
    # Basic analysis
    word_count = len(words)
    sentence_count = len([s for s in sentences if s.strip()])
    avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
    
    # Count special characters
    emoji_count = len([c for c in text if ord(c) > 127])
    hashtag_count = text.count('#')
    question_count = text.count('?')
    exclamation_count = text.count('!')
    
    # Determine tone based on simple heuristics
    if exclamation_count > word_count * 0.02:
        tone = "enthusiastic"
    elif question_count > word_count * 0.01:
        tone = "conversational"
    elif avg_sentence_length > 20:
        tone = "professional"
    elif avg_sentence_length < 10:
        tone = "casual"
    else:
        tone = "neutral"
    
    # Calculate formality (simple heuristic)
    formal_words = ['therefore', 'however', 'furthermore', 'consequently', 'moreover']
    formal_count = sum(1 for word in words if word.lower() in formal_words)
    formality_level = min(1.0, 0.3 + (formal_count / word_count) * 2) if word_count > 0 else 0.5
    
    return {
        "tone": tone,
        "formality_level": round(formality_level, 3),
        "sentence_length_avg": round(avg_sentence_length, 2),
        "vocabulary_complexity": round(min(1.0, word_count / 100), 3),
        "emoji_usage": round(emoji_count / word_count, 3) if word_count > 0 else 0,
        "hashtag_usage": round(hashtag_count / word_count, 3) if word_count > 0 else 0,
        "question_usage": round(question_count / word_count, 3) if word_count > 0 else 0,
        "exclamation_usage": round(exclamation_count / word_count, 3) if word_count > 0 else 0,
        "punctuation_style": "energetic" if exclamation_count > question_count else "conversational",
        "paragraph_structure": "balanced",
        "call_to_action_style": "question_based" if question_count > 0 else "directive",
        "sentiment_polarity": 0.1,
        "sentiment_subjectivity": 0.5,
        "readability_score": 65.0,
        "word_count_avg": word_count,
        "bullet_point_usage": 0.0,
        "paragraph_count_avg": 1.0,
        "technical_terms_ratio": 0.1,
        "personal_pronouns_ratio": 0.05,
        "passive_voice_ratio": 0.1
    }

@fallback_router.post("/profiles", response_model=StyleProfileResponse)
async def create_style_profile(request: StyleProfileRequest, user_id: str = Query(...)):
    """Create a style profile (fallback implementation)"""
    try:
        # Simple analysis of samples
        all_text = " ".join([sample.content for sample in request.samples])
        characteristics = analyze_text_simple(all_text)
        
        # Create profile
        profile_id = len(mock_profiles) + 1
        profile_data = {
            "id": profile_id,
            "user_id": user_id,
            "profile_name": request.profile_name,
            "style_characteristics": characteristics,
            "analysis_confidence": 0.7,  # Mock confidence
            "sample_count": len(request.samples),
            "industry": request.industry,
            "experience_level": request.experience_level,
            "is_active": True,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        mock_profiles[user_id] = profile_data
        
        return StyleProfileResponse(
            profile_id=profile_id,
            user_id=user_id,
            profile_name=request.profile_name,
            style_characteristics=characteristics,
            analysis_confidence=0.7,
            sample_count=len(request.samples),
            industry=request.industry,
            experience_level=request.experience_level,
            is_active=True,
            created_at=profile_data["created_at"],
            updated_at=profile_data["updated_at"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating style profile: {str(e)}")

@fallback_router.get("/profiles/{user_id}", response_model=Optional[StyleProfileResponse])
async def get_user_style_profile(user_id: str):
    """Get user style profile (fallback implementation)"""
    profile = mock_profiles.get(user_id)
    if not profile:
        return None
    
    return StyleProfileResponse(**profile)

@fallback_router.get("/templates", response_model=List[StyleTemplateResponse])
async def get_style_templates(
    category: Optional[str] = Query(None),
    industry: Optional[str] = Query(None),
    featured_only: bool = Query(False)
):
    """Get style templates (fallback implementation)"""
    templates = mock_templates.copy()
    
    if category:
        templates = [t for t in templates if t["category"] == category]
    if industry:
        templates = [t for t in templates if t["industry"] == industry or t["industry"] == "general"]
    if featured_only:
        templates = [t for t in templates if t["is_featured"]]
    
    return [StyleTemplateResponse(**template) for template in templates]

@fallback_router.post("/analyze", response_model=StyleAnalysisResponse)
async def analyze_writing_style(request: StyleAnalysisRequest):
    """Analyze writing style (fallback implementation)"""
    try:
        all_text = " ".join([sample.content for sample in request.samples])
        characteristics = analyze_text_simple(all_text)
        
        return StyleAnalysisResponse(
            style_characteristics=characteristics,
            analysis_confidence=0.7,
            sample_count=len(request.samples),
            analysis_timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing writing style: {str(e)}")

@fallback_router.get("/health", response_model=Dict[str, str])
async def style_health_check():
    """Health check (fallback implementation)"""
    return {
        "status": "healthy (fallback mode)",
        "analyzer": "working (simple)",
        "database": "disconnected (using mock data)",
        "timestamp": datetime.now().isoformat()
    }

@fallback_router.get("/stats/{user_id}", response_model=Dict[str, Any])
async def get_user_style_stats(user_id: str):
    """Get user style stats (fallback implementation)"""
    profile = mock_profiles.get(user_id)
    if not profile:
        return {"message": "No style profile found"}
    
    return {
        "profile_id": profile["id"],
        "profile_name": profile["profile_name"],
        "analysis_confidence": profile["analysis_confidence"],
        "sample_count": profile["sample_count"],
        "industry": profile.get("industry"),
        "experience_level": profile.get("experience_level"),
        "created_at": profile["created_at"],
        "last_analyzed": profile["updated_at"],
        "style_characteristics": profile["style_characteristics"]
    }
