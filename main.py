from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import groq
from supabase import create_client, Client
import config
from datetime import datetime
import uuid

# Import style management modules
from style_api import style_router
from style_database import StyleDatabaseService
from style_api_fallback import fallback_router

app = FastAPI(title=config.APP_NAME, version=config.VERSION)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Style router is included conditionally above based on database availability

# Initialize Groq client
groq_client = groq.Groq(api_key=config.GROQ_API_KEY)

# Initialize Supabase client (with fallback for testing)
try:
    supabase: Client = create_client(
        supabase_url=config.SUPABASE_URL, 
        supabase_key=config.SUPABASE_ANON_KEY
    )
except Exception as e:
    print(f"Warning: Supabase connection failed: {e}")
    print("App will run without database functionality")
    supabase = None

# Initialize style database service
style_db_service = StyleDatabaseService(supabase)

# Determine which router to use based on database availability
if supabase and style_db_service.supabase:
    app.include_router(style_router)
    print("Style management API enabled (database connected)")
else:
    app.include_router(fallback_router)
    print("Style management API enabled (fallback mode - no database)")

# Pydantic models
class PostRequest(BaseModel):
    context: str
    user_id: Optional[str] = None
    style_preference: Optional[str] = "professional"
    use_personal_style: Optional[bool] = False

class PostResponse(BaseModel):
    post_id: str
    content: str
    context: str
    created_at: str
    user_id: Optional[str] = None
    style_used: Optional[str] = None
    style_confidence: Optional[float] = None

class ChatHistory(BaseModel):
    post_id: str
    context: str
    generated_post: str
    user_id: Optional[str] = None
    created_at: str

# System prompt for LinkedIn post generation
LINKEDIN_SYSTEM_PROMPT = """
You are a professional LinkedIn content creator and social media expert. Your task is to create engaging, professional LinkedIn posts based on the context provided by the user.

Guidelines for creating LinkedIn posts:
1. Keep posts short and concise
2. Use a professional yet conversational tone
3. Include relevant hashtags (3-5 hashtags maximum)
4. Structure with clear paragraphs and bullet points when appropriate
5. Include a call-to-action when relevant
6. Make it personal and authentic
7. Focus on value-driven content that provides insights or solutions
8. Include industry-specific terminology when appropriate
9. Make it easy to read and understand


Style preferences:
- Professional: Focus on industry insights, career advice, and business topics
- Casual: More personal stories and informal language
- Technical: Deep dive into technical topics with detailed explanations
- Inspirational: Motivational content with personal anecdotes

Ensure the post is simple , short and to the point.
"""

@app.get("/")
async def root():
    return {"message": "LinkedIn Post Generator API", "version": config.VERSION}

@app.post("/generate-post", response_model=PostResponse)
async def generate_post(request: PostRequest):
    try:
        # Determine which style to use
        style_used = request.style_preference
        style_confidence = 0.0
        system_prompt = LINKEDIN_SYSTEM_PROMPT
        
        # Check if user wants to use personal style and has a profile
        if request.use_personal_style and request.user_id:
            user_profile = style_db_service.get_user_style_profile(request.user_id)
            if user_profile:
                # Use personal style characteristics to customize the prompt
                characteristics = user_profile['style_characteristics']
                style_used = "personal"
                style_confidence = user_profile['analysis_confidence']
                
                # Create personalized system prompt
                system_prompt = f"""
You are a professional LinkedIn content creator who writes in the user's personal style.

User's Writing Style Characteristics:
- Tone: {characteristics.get('tone', 'professional')}
- Formality Level: {characteristics.get('formality_level', 0.7)} (0.0 = very casual, 1.0 = very formal)
- Average Sentence Length: {characteristics.get('sentence_length_avg', 15)} words
- Vocabulary Complexity: {characteristics.get('vocabulary_complexity', 0.6)} (0.0 = simple, 1.0 = complex)
- Emoji Usage: {characteristics.get('emoji_usage', 0.1)} (emojis per word)
- Punctuation Style: {characteristics.get('punctuation_style', 'balanced')}
- Call-to-Action Style: {characteristics.get('call_to_action_style', 'engaging')}
- Hashtag Usage: {characteristics.get('hashtag_usage', 0.02)} (hashtags per word)
- Question Usage: {characteristics.get('question_usage', 0.01)} (questions per word)

Guidelines for creating LinkedIn posts:
1. Match the user's writing tone and formality level
2. Use similar sentence length and structure patterns
3. Apply the same punctuation and formatting style
4. Include hashtags and emojis at the same frequency
5. Use the same call-to-action approach
6. Maintain the user's vocabulary complexity level
7. Keep posts short and concise
8. Make it personal and authentic
9. Focus on value-driven content
10. Dont use bold indicators like ** or __ for emphasis.

Create a LinkedIn post that sounds like the user wrote it themselves.
"""
        
        # Generate LinkedIn post using Groq
        completion = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Context: {request.context}\nStyle: {style_used}\n\nPlease create a LinkedIn post based on this context."}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        generated_post = completion.choices[0].message.content
        
        # Generate unique post ID
        post_id = str(uuid.uuid4())
        
        # Save to Supabase (if available)
        if supabase:
            post_data = {
                "post_id": post_id,
                "context": request.context,
                "generated_post": generated_post,
                "user_id": request.user_id,
                "created_at": datetime.now().isoformat()
            }
            
            try:
                supabase.table("linkedin_posts").insert(post_data).execute()
                
                # Track style usage if personal style was used
                if request.use_personal_style and request.user_id and style_used == "personal":
                    user_profile = style_db_service.get_user_style_profile(request.user_id)
                    if user_profile:
                        style_db_service.track_style_usage(
                            user_id=request.user_id,
                            post_id=post_id,
                            style_profile_id=user_profile['id'],
                            generation_parameters={
                                "temperature": 0.7,
                                "max_tokens": 500,
                                "model": "llama-3.1-8b-instant"
                            },
                            style_confidence=style_confidence
                        )
                        
            except Exception as e:
                print(f"Supabase insert error: {e}")
                # Continue without saving if Supabase fails
        
        return PostResponse(
            post_id=post_id,
            content=generated_post,
            context=request.context,
            created_at=datetime.now().isoformat(),
            user_id=request.user_id,
            style_used=style_used,
            style_confidence=style_confidence
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating post: {str(e)}")

@app.get("/posts/{user_id}", response_model=List[ChatHistory])
async def get_user_posts(user_id: str):
    if not supabase:
        return []
    try:
        # Fetch posts from Supabase
        response = supabase.table("linkedin_posts").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        return response.data
    except Exception as e:
        print(f"Error fetching posts: {e}")
        return []

@app.get("/posts", response_model=List[ChatHistory])
async def get_all_posts():
    if not supabase:
        return []
    try:
        # Fetch all posts from Supabase
        response = supabase.table("linkedin_posts").select("*").order("created_at", desc=True).execute()
        return response.data
    except Exception as e:
        print(f"Error fetching posts: {e}")
        return []

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
