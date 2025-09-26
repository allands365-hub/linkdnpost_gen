from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import groq
from supabase import create_client, Client
import config
from datetime import datetime
import uuid

app = FastAPI(title=config.APP_NAME, version=config.VERSION)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

# Pydantic models
class PostRequest(BaseModel):
    context: str
    user_id: Optional[str] = None
    style_preference: Optional[str] = "professional"

class PostResponse(BaseModel):
    post_id: str
    content: str
    context: str
    created_at: str
    user_id: Optional[str] = None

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
        # Generate LinkedIn post using Groq
        completion = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": LINKEDIN_SYSTEM_PROMPT},
                {"role": "user", "content": f"Context: {request.context}\nStyle: {request.style_preference}\n\nPlease create a LinkedIn post based on this context."}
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
            except Exception as e:
                print(f"Supabase insert error: {e}")
                # Continue without saving if Supabase fails
        
        return PostResponse(
            post_id=post_id,
            content=generated_post,
            context=request.context,
            created_at=datetime.now().isoformat(),
            user_id=request.user_id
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
