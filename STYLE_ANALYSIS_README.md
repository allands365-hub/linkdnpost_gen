# 🎨 Style Analysis Engine

A comprehensive writing style analysis system for the LinkedIn Post Generator that analyzes user writing samples to create personalized style profiles.

## ✨ Features

### **Core Analysis Capabilities**
- **Tone Detection**: Identifies writing tone (professional, casual, analytical, enthusiastic, etc.)
- **Formality Assessment**: Measures formality level from 0.0 (very casual) to 1.0 (very formal)
- **Sentence Structure Analysis**: Analyzes average sentence length and complexity
- **Vocabulary Analysis**: Assesses vocabulary richness and technical term usage
- **Sentiment Analysis**: Determines emotional polarity and subjectivity
- **Punctuation Patterns**: Identifies punctuation style preferences
- **Content Structure**: Analyzes paragraph organization and formatting

### **Advanced Features**
- **Emoji & Hashtag Usage**: Tracks social media formatting preferences
- **Call-to-Action Style**: Identifies how users engage their audience
- **Readability Scoring**: Calculates content readability using Flesch scores
- **Technical Term Detection**: Identifies industry-specific language usage
- **Personal Pronoun Analysis**: Measures personal vs. professional voice
- **Passive Voice Detection**: Analyzes writing voice patterns

### **Style Profile Management**
- **Multi-Sample Analysis**: Combines multiple writing samples for comprehensive profiles
- **Confidence Scoring**: Provides confidence levels for analysis accuracy
- **Template Integration**: Creates profiles from pre-built style templates
- **Continuous Learning**: Updates profiles as users provide more samples
- **Usage Tracking**: Monitors how styles are used in post generation

## 🏗️ Architecture

### **Core Components**

#### **1. StyleAnalyzer Class**
```python
from style_analyzer import StyleAnalyzer

analyzer = StyleAnalyzer()
characteristics, confidence = analyzer.analyze_writing_samples(samples)
```

**Key Methods:**
- `analyze_writing_samples()`: Main analysis function
- `create_style_profile()`: Creates complete style profiles
- `_analyze_single_text()`: Analyzes individual text samples
- `_aggregate_analyses()`: Combines multiple analyses

#### **2. StyleDatabaseService Class**
```python
from style_database import StyleDatabaseService

db_service = StyleDatabaseService()
profile = db_service.create_style_profile(user_id, samples)
```

**Key Methods:**
- `create_style_profile()`: Creates and stores style profiles
- `get_user_style_profile()`: Retrieves user's active profile
- `add_writing_sample()`: Adds new samples to existing profiles
- `create_profile_from_template()`: Creates profiles from templates

#### **3. StyleCharacteristics Data Class**
```python
@dataclass
class StyleCharacteristics:
    tone: str
    formality_level: float
    sentence_length_avg: float
    vocabulary_complexity: float
    emoji_usage: float
    # ... and 15+ more characteristics
```

## 📊 Analysis Metrics

### **Tone Classification**
- **Professional**: Formal, business-focused language
- **Casual**: Informal, conversational tone
- **Analytical**: Data-driven, analytical approach
- **Enthusiastic**: Energetic, positive tone
- **Serious**: Grave, important tone
- **Neutral**: Balanced, objective tone

### **Formality Level (0.0 - 1.0)**
- **0.0 - 0.3**: Very casual (texting, social media)
- **0.3 - 0.6**: Moderately casual (blogs, personal posts)
- **0.6 - 0.8**: Professional (business communication)
- **0.8 - 1.0**: Very formal (academic, legal documents)

### **Vocabulary Complexity (0.0 - 1.0)**
- **0.0 - 0.3**: Simple vocabulary
- **0.3 - 0.6**: Moderate complexity
- **0.6 - 0.8**: Advanced vocabulary
- **0.8 - 1.0**: Highly sophisticated

### **Usage Ratios**
- **Emoji Usage**: Emojis per word
- **Hashtag Usage**: Hashtags per word
- **Question Usage**: Questions per word
- **Technical Terms**: Technical terms per word
- **Personal Pronouns**: Personal pronouns per word

## 🚀 Quick Start

### **Installation**
```bash
# Install additional dependencies
pip install nltk==3.8.1 textstat==0.7.3 spacy==3.7.2

# Download spaCy model (optional but recommended)
python -m spacy download en_core_web_sm
```

### **Basic Usage**

#### **1. Analyze Writing Samples**
```python
from style_analyzer import StyleAnalyzer

analyzer = StyleAnalyzer()

samples = [
    {
        'content': 'Just had an amazing breakthrough in our project! The team worked incredibly hard and we finally cracked the code. What a feeling! 🚀 #TeamWork #Success',
        'content_type': 'linkedin_post'
    },
    {
        'content': 'I believe that continuous learning is the key to professional growth. In my experience, those who invest in their skills consistently outperform their peers.',
        'content_type': 'linkedin_post'
    }
]

characteristics, confidence = analyzer.analyze_writing_samples(samples)
print(f"Tone: {characteristics.tone}")
print(f"Formality: {characteristics.formality_level}")
print(f"Confidence: {confidence}")
```

#### **2. Create Style Profile**
```python
from style_database import StyleDatabaseService

db_service = StyleDatabaseService()

profile = db_service.create_style_profile(
    user_id='user123',
    samples=samples,
    profile_name='My Professional Style',
    industry='technology'
)

print(f"Profile created: {profile['profile_name']}")
print(f"Style characteristics: {profile['style_characteristics']}")
```

#### **3. Get User's Style Profile**
```python
profile = db_service.get_user_style_profile('user123')
if profile:
    print(f"Active profile: {profile['profile_name']}")
    print(f"Tone: {profile['style_characteristics']['tone']}")
```

## 🧪 Testing

### **Run Test Suite**
```bash
python test_style_analyzer.py
```

### **Test Cases Included**
1. **Professional Executive Style**: Formal, authoritative tone
2. **Casual Tech Professional**: Friendly, technical tone
3. **Inspirational Style**: Motivational, energetic tone
4. **Analytical Style**: Data-driven, analytical tone
5. **Style Comparison**: Side-by-side style analysis
6. **Performance Testing**: Large sample processing

### **Expected Output**
```
🧪 Testing Style Analysis Engine
==================================================

📊 Test Case 1: Professional Executive Style
----------------------------------------
✅ Tone: professional
✅ Formality Level: 0.850
✅ Sentence Length: 18.50
✅ Vocabulary Complexity: 0.720
✅ Confidence: 0.750
```

## 🔧 Configuration

### **Dependencies**
- **NLTK**: Natural language processing
- **spaCy**: Advanced NLP (optional)
- **textstat**: Readability analysis
- **Supabase**: Database operations

### **Environment Variables**
```env
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_supabase_anon_key
```

### **Database Schema**
The engine requires the style analysis database schema. Run `style_analysis_schema.sql` in your Supabase database.

## 📈 Performance

### **Benchmarks**
- **Small samples (1-3)**: ~0.1-0.3 seconds
- **Medium samples (5-10)**: ~0.5-1.0 seconds
- **Large samples (20+)**: ~2-5 seconds

### **Optimization Tips**
1. **Use spaCy**: Significantly improves analysis accuracy
2. **Batch Processing**: Process multiple samples together
3. **Caching**: Cache analysis results for repeated samples
4. **Async Processing**: Use async for large-scale analysis

## 🎯 Use Cases

### **1. Personalized Content Generation**
- Analyze user's writing style
- Generate content that matches their voice
- Maintain consistency across posts

### **2. Style Template Matching**
- Match users to pre-built style templates
- Recommend styles based on industry/role
- Provide style suggestions

### **3. Content Optimization**
- Analyze existing content performance
- Suggest style improvements
- Track style evolution over time

### **4. Team Style Analysis**
- Analyze team writing patterns
- Identify style consistency issues
- Train team members on style preferences

## 🔮 Future Enhancements

### **Planned Features**
- **Multi-language Support**: Analyze styles in different languages
- **Industry-Specific Analysis**: Specialized analysis for different industries
- **Real-time Learning**: Continuous style updates from user feedback
- **Style Transfer**: Apply one style to different content types
- **A/B Testing**: Test different styles for optimal engagement

### **Advanced Analytics**
- **Style Performance Metrics**: Track which styles perform best
- **Engagement Correlation**: Link styles to engagement rates
- **Trend Analysis**: Identify style trends over time
- **Competitive Analysis**: Compare styles with industry benchmarks

## 🐛 Troubleshooting

### **Common Issues**

#### **1. NLTK Data Missing**
```python
import nltk
nltk.download('punkt')
nltk.download('vader_lexicon')
nltk.download('stopwords')
```

#### **2. spaCy Model Not Found**
```bash
python -m spacy download en_core_web_sm
```

#### **3. Low Confidence Scores**
- Provide more writing samples (3-5 recommended)
- Ensure samples are diverse in content type
- Check sample quality and length

#### **4. Database Connection Issues**
- Verify Supabase credentials
- Check database schema is properly installed
- Ensure network connectivity

## 📚 API Reference

### **StyleAnalyzer Methods**

#### **`analyze_writing_samples(samples: List[Dict]) -> Tuple[StyleCharacteristics, float]`**
Analyzes writing samples and returns characteristics and confidence score.

**Parameters:**
- `samples`: List of dictionaries with 'content' and 'content_type' keys

**Returns:**
- `StyleCharacteristics`: Analyzed style characteristics
- `float`: Confidence score (0.0-1.0)

#### **`create_style_profile(user_id: str, samples: List[Dict], profile_name: str, industry: str) -> Dict`**
Creates a complete style profile from writing samples.

**Parameters:**
- `user_id`: User identifier
- `samples`: Writing samples to analyze
- `profile_name`: Name for the profile
- `industry`: User's industry

**Returns:**
- `Dict`: Complete style profile data

### **StyleDatabaseService Methods**

#### **`create_style_profile(user_id: str, samples: List[Dict], profile_name: str, industry: str) -> Dict`**
Creates and stores a style profile in the database.

#### **`get_user_style_profile(user_id: str) -> Optional[Dict]`**
Retrieves the active style profile for a user.

#### **`add_writing_sample(user_id: str, content: str, content_type: str) -> bool`**
Adds a new writing sample to the user's active profile.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is part of the LinkedIn Post Generator and follows the same MIT License.

---

**Happy Style Analyzing! 🎨✨**
