# 🚀 LinkedIn Post Generator API Documentation

Complete API documentation for the LinkedIn Post Generator with Style Management capabilities.

## 📋 Base URL
```
http://localhost:8000
```

## 🔧 Authentication
Currently no authentication required. In production, implement proper authentication.

## 📚 API Endpoints

### **Core Post Generation**

#### **Generate LinkedIn Post**
```http
POST /generate-post
```

**Request Body:**
```json
{
  "context": "I just completed a major project at work and learned valuable lessons about teamwork and leadership",
  "user_id": "user_123",
  "style_preference": "professional",
  "use_personal_style": true
}
```

**Response:**
```json
{
  "post_id": "uuid-string",
  "content": "Generated LinkedIn post content...",
  "context": "Original context...",
  "created_at": "2024-01-01T00:00:00Z",
  "user_id": "user_123",
  "style_used": "personal",
  "style_confidence": 0.85
}
```

**Parameters:**
- `context` (required): Description of what to post about
- `user_id` (optional): User identifier
- `style_preference` (optional): Predefined style (professional, casual, technical, inspirational)
- `use_personal_style` (optional): Whether to use user's personal writing style

---

### **Style Management Endpoints**

#### **Create Style Profile**
```http
POST /style/profiles?user_id=user_123
```

**Request Body:**
```json
{
  "profile_name": "My Professional Style",
  "samples": [
    {
      "content": "Just had an amazing breakthrough in our project! The team worked incredibly hard and we finally cracked the code. What a feeling! 🚀 #TeamWork #Success",
      "content_type": "linkedin_post",
      "title": "Project Success Post",
      "context": "Celebrating a major milestone"
    },
    {
      "content": "I believe that continuous learning is the key to professional growth. In my experience, those who invest in their skills consistently outperform their peers.",
      "content_type": "linkedin_post"
    }
  ],
  "industry": "technology",
  "experience_level": "senior"
}
```

**Response:**
```json
{
  "profile_id": 1,
  "user_id": "user_123",
  "profile_name": "My Professional Style",
  "style_characteristics": {
    "tone": "professional",
    "formality_level": 0.750,
    "sentence_length_avg": 16.5,
    "vocabulary_complexity": 0.680,
    "emoji_usage": 0.020,
    "hashtag_usage": 0.015,
    "sentiment_polarity": 0.120,
    "readability_score": 65.2
  },
  "analysis_confidence": 0.850,
  "sample_count": 2,
  "industry": "technology",
  "experience_level": "senior",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### **Get User Style Profile**
```http
GET /style/profiles/{user_id}
```

**Response:**
```json
{
  "profile_id": 1,
  "user_id": "user_123",
  "profile_name": "My Professional Style",
  "style_characteristics": { /* style data */ },
  "analysis_confidence": 0.850,
  "sample_count": 2,
  "industry": "technology",
  "experience_level": "senior",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### **Update Style Profile**
```http
PUT /style/profiles/{profile_id}
```

**Request Body:**
```json
{
  "profile_name": "Updated Style Name",
  "industry": "consulting",
  "experience_level": "executive",
  "is_active": true
}
```

**Response:**
```json
{
  "message": "Style profile updated successfully"
}
```

#### **Delete Style Profile**
```http
DELETE /style/profiles/{profile_id}
```

**Response:**
```json
{
  "message": "Style profile deactivated successfully"
}
```

---

### **Writing Sample Management**

#### **Add Writing Sample**
```http
POST /style/samples?user_id=user_123&content=New writing sample&content_type=linkedin_post
```

**Query Parameters:**
- `user_id` (required): User identifier
- `content` (required): Writing sample content
- `content_type` (optional): Type of content (linkedin_post, email, article, blog, other)
- `title` (optional): Optional title
- `context` (optional): Optional context

**Response:**
```json
{
  "message": "Writing sample added successfully and profile re-analyzed"
}
```

#### **Get User Writing Samples**
```http
GET /style/samples/{user_id}?limit=10
```

**Query Parameters:**
- `limit` (optional): Maximum number of samples (1-50, default: 10)

**Response:**
```json
[
  {
    "id": 1,
    "sample_id": "uuid-string",
    "user_id": "user_123",
    "style_profile_id": 1,
    "content": "Writing sample content...",
    "content_type": "linkedin_post",
    "word_count": 45,
    "title": "Sample Title",
    "context": "Sample context",
    "is_public": false,
    "is_analyzed": true,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

---

### **Style Templates**

#### **Get Style Templates**
```http
GET /style/templates?category=professional&industry=technology&featured_only=true
```

**Query Parameters:**
- `category` (optional): Filter by category
- `industry` (optional): Filter by industry
- `featured_only` (optional): Show only featured templates

**Response:**
```json
[
  {
    "template_id": "professional_executive",
    "template_name": "Executive Professional",
    "description": "Formal, authoritative tone for senior executives",
    "style_characteristics": {
      "tone": "professional",
      "formality_level": 0.9,
      "sentence_length_avg": 18,
      "vocabulary_complexity": 0.8
    },
    "category": "professional",
    "industry": "general",
    "difficulty_level": "intermediate",
    "is_featured": true,
    "usage_count": 150,
    "rating_avg": 4.5
  }
]
```

#### **Create Profile from Template**
```http
POST /style/profiles/from-template?user_id=user_123&template_id=professional_executive&profile_name=My Executive Style
```

**Query Parameters:**
- `user_id` (required): User identifier
- `template_id` (required): Template ID to use
- `profile_name` (optional): Custom name for the profile

**Response:**
```json
{
  "profile_id": 2,
  "user_id": "user_123",
  "profile_name": "My Executive Style",
  "style_characteristics": { /* template characteristics */ },
  "analysis_confidence": 0.800,
  "sample_count": 0,
  "industry": "general",
  "experience_level": "intermediate",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### **Style Analysis**

#### **Analyze Writing Style**
```http
POST /style/analyze
```

**Request Body:**
```json
{
  "samples": [
    {
      "content": "Sample writing content to analyze...",
      "content_type": "linkedin_post"
    }
  ],
  "user_id": "user_123"
}
```

**Response:**
```json
{
  "style_characteristics": {
    "tone": "professional",
    "formality_level": 0.750,
    "sentence_length_avg": 16.5,
    "vocabulary_complexity": 0.680,
    "emoji_usage": 0.020,
    "hashtag_usage": 0.015,
    "sentiment_polarity": 0.120,
    "readability_score": 65.2
  },
  "analysis_confidence": 0.850,
  "sample_count": 1,
  "analysis_timestamp": "2024-01-01T00:00:00Z"
}
```

---

### **Usage Tracking**

#### **Track Style Usage**
```http
POST /style/usage/track?user_id=user_123
```

**Request Body:**
```json
{
  "post_id": "post_uuid",
  "style_profile_id": 1,
  "generation_parameters": {
    "temperature": 0.7,
    "max_tokens": 500,
    "model": "llama-3.1-8b-instant"
  },
  "style_confidence": 0.85,
  "user_feedback": "positive",
  "user_rating": 5
}
```

**Response:**
```json
{
  "message": "Style usage tracked successfully"
}
```

---

### **Utility Endpoints**

#### **Style Health Check**
```http
GET /style/health
```

**Response:**
```json
{
  "status": "healthy",
  "analyzer": "working",
  "database": "connected",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

#### **Get User Style Stats**
```http
GET /style/stats/{user_id}
```

**Response:**
```json
{
  "profile_id": 1,
  "profile_name": "My Professional Style",
  "analysis_confidence": 0.850,
  "sample_count": 5,
  "industry": "technology",
  "experience_level": "senior",
  "created_at": "2024-01-01T00:00:00Z",
  "last_analyzed": "2024-01-01T00:00:00Z",
  "style_characteristics": { /* full characteristics */ }
}
```

---

### **Post History (Existing)**

#### **Get User Posts**
```http
GET /posts/{user_id}
```

#### **Get All Posts**
```http
GET /posts
```

---

## 📊 Style Characteristics

The style analysis engine analyzes 20+ characteristics:

### **Core Metrics**
- **tone**: Writing tone (professional, casual, analytical, enthusiastic, serious, neutral)
- **formality_level**: 0.0-1.0 scale from casual to formal
- **sentence_length_avg**: Average words per sentence
- **vocabulary_complexity**: 0.0-1.0 scale of vocabulary sophistication
- **sentiment_polarity**: -1.0 to 1.0 emotional tone
- **sentiment_subjectivity**: 0.0-1.0 personal vs. objective voice

### **Usage Patterns**
- **emoji_usage**: Emojis per word ratio
- **hashtag_usage**: Hashtags per word ratio
- **question_usage**: Questions per word ratio
- **exclamation_usage**: Exclamations per word ratio
- **bullet_point_usage**: Bullet points per sample

### **Structure & Style**
- **punctuation_style**: Style of punctuation (formal, casual, energetic, etc.)
- **paragraph_structure**: Organization style (structured, detailed, concise, etc.)
- **call_to_action_style**: CTA approach (question_based, inspiring, directive)
- **readability_score**: Flesch readability score
- **technical_terms_ratio**: Technical language usage
- **personal_pronouns_ratio**: Personal vs. professional voice

---

## 🔧 Error Handling

### **Common Error Responses**

#### **400 Bad Request**
```json
{
  "detail": "No updates provided"
}
```

#### **404 Not Found**
```json
{
  "detail": "Style profile not found"
}
```

#### **500 Internal Server Error**
```json
{
  "detail": "Error creating style profile: [error details]"
}
```

---

## 🚀 Quick Start Examples

### **1. Create a Style Profile**
```bash
curl -X POST "http://localhost:8000/style/profiles?user_id=test_user" \
  -H "Content-Type: application/json" \
  -d '{
    "profile_name": "My Style",
    "samples": [
      {
        "content": "Just shipped a new feature! The team crushed it! 🚀 #coding #success",
        "content_type": "linkedin_post"
      }
    ],
    "industry": "technology"
  }'
```

### **2. Generate Post with Personal Style**
```bash
curl -X POST "http://localhost:8000/generate-post" \
  -H "Content-Type: application/json" \
  -d '{
    "context": "I learned something new about AI today",
    "user_id": "test_user",
    "use_personal_style": true
  }'
```

### **3. Analyze Writing Style**
```bash
curl -X POST "http://localhost:8000/style/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "samples": [
      {
        "content": "This is a sample of my writing style for analysis.",
        "content_type": "linkedin_post"
      }
    ],
    "user_id": "test_user"
  }'
```

---

## 📈 Rate Limits

Currently no rate limits implemented. In production, consider implementing:
- 100 requests per minute per user
- 1000 requests per hour per user
- 10,000 requests per day per user

---

## 🔒 Security Considerations

1. **Input Validation**: All inputs are validated using Pydantic models
2. **SQL Injection**: Using parameterized queries through Supabase
3. **CORS**: Configured for development (adjust for production)
4. **Authentication**: Implement proper auth in production
5. **Rate Limiting**: Add rate limiting for production use

---

## 📝 Changelog

### **Version 1.0.0**
- Initial release with basic post generation
- Added comprehensive style management
- Integrated personal style analysis
- Added style templates and usage tracking

---

**Happy API Building! 🚀**
