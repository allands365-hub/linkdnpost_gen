-- =====================================================
-- Writing Style Analysis Database Schema
-- Extends the existing LinkedIn Post Generator schema
-- Version: 2.0
-- Last Updated: 2024
-- =====================================================

-- This schema extends the existing LinkedIn Post Generator database
-- with comprehensive writing style analysis capabilities.
-- 
-- Features:
-- - User writing style profiles with detailed characteristics
-- - Writing sample collection and analysis
-- - Style templates and community sharing
-- - Usage tracking and performance analytics
-- - Continuous learning from user feedback
-- =====================================================

-- =====================================================
-- 1. USER STYLE PROFILES TABLE
-- Stores comprehensive writing style profiles for each user
-- =====================================================
CREATE TABLE IF NOT EXISTS user_style_profiles (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    profile_name VARCHAR(255) NOT NULL DEFAULT 'Default Style',
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Style Characteristics (JSON structure)
    style_characteristics JSONB NOT NULL DEFAULT '{}',
    -- Example structure:
    -- {
    --   "tone": "professional",
    --   "formality_level": 0.8,
    --   "sentence_length_avg": 15.5,
    --   "vocabulary_complexity": 0.6,
    --   "emoji_usage": 0.2,
    --   "punctuation_style": "moderate",
    --   "paragraph_structure": "structured",
    --   "call_to_action_style": "question_based"
    -- }
    
    -- Writing Samples (Array of sample texts with metadata)
    writing_samples JSONB NOT NULL DEFAULT '[]',
    -- Example structure:
    -- [
    --   {
    --     "sample_id": "uuid",
    --     "content": "Sample text...",
    --     "content_type": "linkedin_post",
    --     "word_count": 150,
    --     "created_at": "2024-01-01T00:00:00Z"
    --   }
    -- ]
    
    -- Style Metadata
    industry VARCHAR(100),
    experience_level VARCHAR(50), -- junior, mid, senior, executive
    content_focus_areas TEXT[], -- array of focus areas
    target_audience VARCHAR(100),
    
    -- Analysis Results
    analysis_confidence FLOAT DEFAULT 0.0, -- 0.0 to 1.0
    last_analyzed_at TIMESTAMP WITH TIME ZONE,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT unique_active_profile_per_user UNIQUE (user_id, is_active) DEFERRABLE INITIALLY DEFERRED,
    CONSTRAINT valid_confidence_score CHECK (analysis_confidence >= 0.0 AND analysis_confidence <= 1.0),
    CONSTRAINT valid_experience_level CHECK (experience_level IN ('junior', 'mid', 'senior', 'executive', 'intermediate'))
);

-- =====================================================
-- 2. WRITING SAMPLES TABLE
-- Stores individual writing samples for analysis
-- =====================================================
CREATE TABLE IF NOT EXISTS writing_samples (
    id SERIAL PRIMARY KEY,
    sample_id VARCHAR(255) UNIQUE NOT NULL,
    user_id VARCHAR(255) NOT NULL,
    style_profile_id INTEGER REFERENCES user_style_profiles(id) ON DELETE CASCADE,
    
    -- Sample Content
    content TEXT NOT NULL,
    content_type VARCHAR(50) NOT NULL, -- linkedin_post, email, article, blog, etc.
    word_count INTEGER NOT NULL,
    
    -- Sample Metadata
    title VARCHAR(255),
    context TEXT, -- Additional context about the sample
    is_public BOOLEAN DEFAULT FALSE,
    
    -- Analysis Status
    is_analyzed BOOLEAN DEFAULT FALSE,
    analysis_results JSONB DEFAULT '{}',
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT valid_word_count CHECK (word_count > 0),
    CONSTRAINT valid_content_type CHECK (content_type IN ('linkedin_post', 'email', 'article', 'blog', 'social_media', 'other'))
);

-- =====================================================
-- 3. STYLE ANALYSIS RESULTS TABLE
-- Stores detailed analysis results for each style profile
-- =====================================================
CREATE TABLE IF NOT EXISTS style_analysis_results (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    style_profile_id INTEGER REFERENCES user_style_profiles(id) ON DELETE CASCADE,
    
    -- Analysis Type and Results
    analysis_type VARCHAR(100) NOT NULL, -- tone, structure, vocabulary, sentiment, etc.
    analysis_results JSONB NOT NULL,
    confidence_score FLOAT NOT NULL, -- 0.0 to 1.0
    
    -- Analysis Metadata
    sample_count INTEGER NOT NULL DEFAULT 0,
    analysis_version VARCHAR(20) DEFAULT '1.0',
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =====================================================
-- 4. STYLE TEMPLATES TABLE
-- Pre-built style templates for different use cases
-- =====================================================
CREATE TABLE IF NOT EXISTS style_templates (
    id SERIAL PRIMARY KEY,
    template_id VARCHAR(255) UNIQUE NOT NULL,
    template_name VARCHAR(255) NOT NULL,
    description TEXT,
    
    -- Template Content
    style_characteristics JSONB NOT NULL,
    example_prompts JSONB NOT NULL, -- Array of example prompts
    sample_outputs JSONB NOT NULL, -- Array of sample outputs
    
    -- Template Metadata
    category VARCHAR(100) NOT NULL, -- professional, casual, technical, etc.
    industry VARCHAR(100),
    difficulty_level VARCHAR(20) DEFAULT 'intermediate', -- beginner, intermediate, advanced
    is_public BOOLEAN DEFAULT TRUE,
    is_featured BOOLEAN DEFAULT FALSE,
    
    -- Usage Statistics
    usage_count INTEGER DEFAULT 0,
    rating_avg FLOAT DEFAULT 0.0,
    rating_count INTEGER DEFAULT 0,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =====================================================
-- 5. USER STYLE PREFERENCES TABLE
-- User preferences for style generation
-- =====================================================
CREATE TABLE IF NOT EXISTS user_style_preferences (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL UNIQUE,
    
    -- Generation Preferences
    default_temperature FLOAT DEFAULT 0.7,
    default_max_tokens INTEGER DEFAULT 500,
    preferred_style_elements JSONB DEFAULT '{}',
    -- Example: {"use_emojis": true, "include_hashtags": true, "call_to_action": "question"}
    
    -- Content Preferences
    content_length_preference VARCHAR(20) DEFAULT 'medium', -- short, medium, long
    hashtag_usage_preference VARCHAR(20) DEFAULT 'moderate', -- none, light, moderate, heavy
    emoji_usage_preference VARCHAR(20) DEFAULT 'light', -- none, light, moderate, heavy
    
    -- Context-Specific Styles
    context_styles JSONB DEFAULT '{}',
    -- Example: {"announcement": "formal", "personal_update": "casual", "thought_leadership": "professional"}
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =====================================================
-- 6. STYLE USAGE TRACKING TABLE
-- Tracks how styles are used in post generation
-- =====================================================
CREATE TABLE IF NOT EXISTS style_usage_tracking (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    style_profile_id INTEGER REFERENCES user_style_profiles(id) ON DELETE SET NULL,
    post_id VARCHAR(255) REFERENCES linkedin_posts(post_id) ON DELETE CASCADE,
    
    -- Usage Details
    generation_parameters JSONB NOT NULL,
    style_confidence FLOAT DEFAULT 0.0,
    user_feedback VARCHAR(20), -- positive, negative, neutral
    user_rating INTEGER CHECK (user_rating >= 1 AND user_rating <= 5),
    
    -- Performance Metrics
    generation_time_ms INTEGER,
    tokens_used INTEGER,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =====================================================
-- 7. STYLE LEARNING DATA TABLE
-- Stores data for continuous style learning
-- =====================================================
CREATE TABLE IF NOT EXISTS style_learning_data (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    style_profile_id INTEGER REFERENCES user_style_profiles(id) ON DELETE CASCADE,
    
    -- Learning Data
    original_content TEXT NOT NULL,
    generated_content TEXT NOT NULL,
    user_corrections TEXT, -- User's corrections to generated content
    feedback_type VARCHAR(50), -- correction, improvement, preference
    
    -- Learning Metadata
    learning_confidence FLOAT DEFAULT 0.0,
    is_processed BOOLEAN DEFAULT FALSE,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =====================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================

-- User Style Profiles Indexes
CREATE INDEX IF NOT EXISTS idx_user_style_profiles_user_id ON user_style_profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_user_style_profiles_active ON user_style_profiles(user_id, is_active) WHERE is_active = TRUE;
CREATE INDEX IF NOT EXISTS idx_user_style_profiles_industry ON user_style_profiles(industry);

-- Writing Samples Indexes
CREATE INDEX IF NOT EXISTS idx_writing_samples_user_id ON writing_samples(user_id);
CREATE INDEX IF NOT EXISTS idx_writing_samples_style_profile_id ON writing_samples(style_profile_id);
CREATE INDEX IF NOT EXISTS idx_writing_samples_content_type ON writing_samples(content_type);
CREATE INDEX IF NOT EXISTS idx_writing_samples_analyzed ON writing_samples(is_analyzed);

-- Style Analysis Results Indexes
CREATE INDEX IF NOT EXISTS idx_style_analysis_user_id ON style_analysis_results(user_id);
CREATE INDEX IF NOT EXISTS idx_style_analysis_profile_id ON style_analysis_results(style_profile_id);
CREATE INDEX IF NOT EXISTS idx_style_analysis_type ON style_analysis_results(analysis_type);

-- Style Templates Indexes
CREATE INDEX IF NOT EXISTS idx_style_templates_category ON style_templates(category);
CREATE INDEX IF NOT EXISTS idx_style_templates_industry ON style_templates(industry);
CREATE INDEX IF NOT EXISTS idx_style_templates_public ON style_templates(is_public) WHERE is_public = TRUE;
CREATE INDEX IF NOT EXISTS idx_style_templates_featured ON style_templates(is_featured) WHERE is_featured = TRUE;

-- Style Usage Tracking Indexes
CREATE INDEX IF NOT EXISTS idx_style_usage_user_id ON style_usage_tracking(user_id);
CREATE INDEX IF NOT EXISTS idx_style_usage_profile_id ON style_usage_tracking(style_profile_id);
CREATE INDEX IF NOT EXISTS idx_style_usage_created_at ON style_usage_tracking(created_at);

-- Style Learning Data Indexes
CREATE INDEX IF NOT EXISTS idx_style_learning_user_id ON style_learning_data(user_id);
CREATE INDEX IF NOT EXISTS idx_style_learning_profile_id ON style_learning_data(style_profile_id);
CREATE INDEX IF NOT EXISTS idx_style_learning_processed ON style_learning_data(is_processed) WHERE is_processed = FALSE;

-- =====================================================
-- TRIGGERS FOR AUTOMATIC UPDATES
-- =====================================================

-- Update triggers for all tables (using IF NOT EXISTS approach)
DO $$
BEGIN
    -- Create trigger for user_style_profiles
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'update_user_style_profiles_updated_at') THEN
        CREATE TRIGGER update_user_style_profiles_updated_at 
            BEFORE UPDATE ON user_style_profiles 
            FOR EACH ROW 
            EXECUTE FUNCTION update_updated_at_column();
    END IF;

    -- Create trigger for writing_samples
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'update_writing_samples_updated_at') THEN
        CREATE TRIGGER update_writing_samples_updated_at 
            BEFORE UPDATE ON writing_samples 
            FOR EACH ROW 
            EXECUTE FUNCTION update_updated_at_column();
    END IF;

    -- Create trigger for style_analysis_results
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'update_style_analysis_results_updated_at') THEN
        CREATE TRIGGER update_style_analysis_results_updated_at 
            BEFORE UPDATE ON style_analysis_results 
            FOR EACH ROW 
            EXECUTE FUNCTION update_updated_at_column();
    END IF;

    -- Create trigger for style_templates
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'update_style_templates_updated_at') THEN
        CREATE TRIGGER update_style_templates_updated_at 
            BEFORE UPDATE ON style_templates 
            FOR EACH ROW 
            EXECUTE FUNCTION update_updated_at_column();
    END IF;

    -- Create trigger for user_style_preferences
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'update_user_style_preferences_updated_at') THEN
        CREATE TRIGGER update_user_style_preferences_updated_at 
            BEFORE UPDATE ON user_style_preferences 
            FOR EACH ROW 
            EXECUTE FUNCTION update_updated_at_column();
    END IF;
END $$;

-- =====================================================
-- SAMPLE DATA FOR TESTING
-- =====================================================

-- Insert sample style templates
INSERT INTO style_templates (template_id, template_name, description, style_characteristics, example_prompts, sample_outputs, category, industry, is_featured) VALUES
('professional_executive', 'Executive Professional', 'Formal, authoritative tone for senior executives', 
 '{"tone": "professional", "formality_level": 0.9, "sentence_length_avg": 18, "vocabulary_complexity": 0.8, "emoji_usage": 0.1, "call_to_action_style": "directive", "paragraph_structure": "structured", "punctuation_style": "formal"}',
 '["Share insights about leadership transformation", "Discuss strategic business decisions", "Reflect on organizational change"]',
 '["As leaders, we must continuously evolve our approach to meet changing market demands. The key lies in fostering innovation while maintaining operational excellence. What strategies have you found most effective in driving organizational transformation? #Leadership #Strategy #Innovation"]',
 'professional', 'general', TRUE),

('casual_tech', 'Casual Tech Professional', 'Friendly, approachable tone for tech professionals', 
 '{"tone": "casual", "formality_level": 0.4, "sentence_length_avg": 12, "vocabulary_complexity": 0.6, "emoji_usage": 0.3, "call_to_action_style": "conversational", "paragraph_structure": "flexible", "punctuation_style": "relaxed"}',
 '["Share a coding breakthrough", "Discuss new technology trends", "Talk about developer experiences"]',
 '["Just had one of those aha moments while debugging 🐛 Sometimes the best solutions come from stepping back and looking at the problem differently. What is your favorite debugging technique? #Coding #TechLife #ProblemSolving"]',
 'casual', 'technology', TRUE),

('thought_leader', 'Industry Thought Leader', 'Insightful, analytical tone for industry experts', 
 '{"tone": "analytical", "formality_level": 0.7, "sentence_length_avg": 20, "vocabulary_complexity": 0.8, "emoji_usage": 0.1, "call_to_action_style": "thoughtful", "paragraph_structure": "analytical", "punctuation_style": "precise"}',
 '["Share industry insights", "Analyze market trends", "Discuss future predictions"]',
 '["The landscape of industry is shifting rapidly, driven by technological advancement and changing consumer expectations. Organizations that fail to adapt risk obsolescence. How is your industry evolving, and what steps are you taking to stay ahead? #IndustryInsights #Innovation #FutureOfWork"]',
 'professional', 'general', TRUE),

('startup_founder', 'Startup Founder', 'Energetic, passionate tone for entrepreneurs', 
 '{"tone": "enthusiastic", "formality_level": 0.5, "sentence_length_avg": 14, "vocabulary_complexity": 0.7, "emoji_usage": 0.4, "call_to_action_style": "inspiring", "paragraph_structure": "dynamic", "punctuation_style": "energetic"}',
 '["Share startup journey insights", "Discuss entrepreneurial challenges", "Celebrate milestones"]',
 '["Building a startup is like riding a rollercoaster 🎢 - thrilling, terrifying, and absolutely worth it! Every setback teaches you something valuable. What is the biggest lesson you have learned on your entrepreneurial journey? #StartupLife #Entrepreneurship #Growth"]',
 'casual', 'startup', TRUE),

('consultant', 'Business Consultant', 'Professional yet approachable tone for consultants', 
 '{"tone": "consultative", "formality_level": 0.6, "sentence_length_avg": 16, "vocabulary_complexity": 0.7, "emoji_usage": 0.2, "call_to_action_style": "engaging", "paragraph_structure": "logical", "punctuation_style": "balanced"}',
 '["Share consulting insights", "Discuss client success stories", "Provide industry analysis"]',
 '["In my experience working with clients across various industries, I have noticed a common pattern: the most successful transformations happen when teams embrace change rather than resist it. What is your approach to managing organizational change? #Consulting #ChangeManagement #BusinessStrategy"]',
 'professional', 'consulting', FALSE);

-- Insert sample user style preferences
INSERT INTO user_style_preferences (user_id, default_temperature, default_max_tokens, content_length_preference, hashtag_usage_preference, emoji_usage_preference) VALUES
('sample_user', 0.7, 500, 'medium', 'moderate', 'light');

-- =====================================================
-- USEFUL VIEWS FOR QUERYING
-- =====================================================

-- View for active user style profiles with analysis confidence
CREATE OR REPLACE VIEW active_user_styles AS
SELECT 
    usp.id,
    usp.user_id,
    usp.profile_name,
    usp.style_characteristics,
    usp.industry,
    usp.experience_level,
    usp.analysis_confidence,
    usp.last_analyzed_at,
    usp.created_at,
    COUNT(ws.id) as sample_count
FROM user_style_profiles usp
LEFT JOIN writing_samples ws ON usp.id = ws.style_profile_id
WHERE usp.is_active = TRUE
GROUP BY usp.id, usp.user_id, usp.profile_name, usp.style_characteristics, 
         usp.industry, usp.experience_level, usp.analysis_confidence, 
         usp.last_analyzed_at, usp.created_at;

-- View for style usage statistics
CREATE OR REPLACE VIEW style_usage_stats AS
SELECT 
    usp.id as style_profile_id,
    usp.user_id,
    usp.profile_name,
    COUNT(sut.id) as total_uses,
    AVG(sut.user_rating) as avg_rating,
    AVG(sut.style_confidence) as avg_confidence,
    COUNT(CASE WHEN sut.user_feedback = 'positive' THEN 1 END) as positive_feedback_count
FROM user_style_profiles usp
LEFT JOIN style_usage_tracking sut ON usp.id = sut.style_profile_id
WHERE usp.is_active = TRUE
GROUP BY usp.id, usp.user_id, usp.profile_name;

-- =====================================================
-- FUNCTIONS FOR STYLE ANALYSIS
-- =====================================================

-- Function to get user's active style profile
CREATE OR REPLACE FUNCTION get_user_active_style(user_id_param VARCHAR(255))
RETURNS TABLE (
    profile_id INTEGER,
    profile_name VARCHAR(255),
    style_characteristics JSONB,
    analysis_confidence FLOAT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        usp.id,
        usp.profile_name,
        usp.style_characteristics,
        usp.analysis_confidence
    FROM user_style_profiles usp
    WHERE usp.user_id = user_id_param 
    AND usp.is_active = TRUE
    ORDER BY usp.updated_at DESC
    LIMIT 1;
END;
$$ LANGUAGE plpgsql;

-- Function to update style analysis confidence
CREATE OR REPLACE FUNCTION update_style_confidence(
    profile_id INTEGER,
    new_confidence FLOAT
)
RETURNS VOID AS $$
BEGIN
    UPDATE user_style_profiles 
    SET 
        analysis_confidence = new_confidence,
        last_analyzed_at = NOW(),
        updated_at = NOW()
    WHERE id = profile_id;
END;
$$ LANGUAGE plpgsql;

-- Function to check if user has an active style profile
CREATE OR REPLACE FUNCTION user_has_active_style(user_id_param VARCHAR(255))
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM user_style_profiles 
        WHERE user_id = user_id_param AND is_active = TRUE
    );
END;
$$ LANGUAGE plpgsql;

-- Function to get style profile statistics
CREATE OR REPLACE FUNCTION get_style_profile_stats(profile_id_param INTEGER)
RETURNS TABLE (
    total_samples INTEGER,
    avg_confidence FLOAT,
    last_analyzed TIMESTAMP WITH TIME ZONE,
    usage_count BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(ws.id)::INTEGER as total_samples,
        AVG(usp.analysis_confidence) as avg_confidence,
        usp.last_analyzed_at as last_analyzed,
        COUNT(sut.id) as usage_count
    FROM user_style_profiles usp
    LEFT JOIN writing_samples ws ON usp.id = ws.style_profile_id
    LEFT JOIN style_usage_tracking sut ON usp.id = sut.style_profile_id
    WHERE usp.id = profile_id_param
    GROUP BY usp.id, usp.analysis_confidence, usp.last_analyzed_at;
END;
$$ LANGUAGE plpgsql;

-- Function to get recommended style templates for a user
CREATE OR REPLACE FUNCTION get_recommended_templates(
    user_industry VARCHAR(100) DEFAULT NULL,
    user_experience VARCHAR(50) DEFAULT NULL
)
RETURNS TABLE (
    template_id VARCHAR(255),
    template_name VARCHAR(255),
    description TEXT,
    category VARCHAR(100),
    industry VARCHAR(100),
    rating_avg FLOAT,
    usage_count INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        st.template_id,
        st.template_name,
        st.description,
        st.category,
        st.industry,
        st.rating_avg,
        st.usage_count
    FROM style_templates st
    WHERE st.is_public = TRUE
    AND (user_industry IS NULL OR st.industry = user_industry OR st.industry = 'general')
    AND (user_experience IS NULL OR st.difficulty_level = user_experience)
    ORDER BY st.is_featured DESC, st.rating_avg DESC, st.usage_count DESC;
END;
$$ LANGUAGE plpgsql;

-- Function to create a new style profile from template
CREATE OR REPLACE FUNCTION create_style_profile_from_template(
    user_id_param VARCHAR(255),
    template_id_param VARCHAR(255),
    profile_name_param VARCHAR(255) DEFAULT NULL
)
RETURNS INTEGER AS $$
DECLARE
    new_profile_id INTEGER;
    template_data RECORD;
BEGIN
    -- Get template data
    SELECT * INTO template_data 
    FROM style_templates 
    WHERE template_id = template_id_param AND is_public = TRUE;
    
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Template not found or not public';
    END IF;
    
    -- Deactivate existing active profile
    UPDATE user_style_profiles 
    SET is_active = FALSE 
    WHERE user_id = user_id_param AND is_active = TRUE;
    
    -- Create new profile
    INSERT INTO user_style_profiles (
        user_id, 
        profile_name, 
        style_characteristics, 
        industry, 
        experience_level,
        analysis_confidence,
        is_active
    ) VALUES (
        user_id_param,
        COALESCE(profile_name_param, template_data.template_name),
        template_data.style_characteristics,
        template_data.industry,
        'intermediate',
        0.8, -- High confidence for template-based profiles
        TRUE
    ) RETURNING id INTO new_profile_id;
    
    -- Update template usage count
    UPDATE style_templates 
    SET usage_count = usage_count + 1 
    WHERE template_id = template_id_param;
    
    RETURN new_profile_id;
END;
$$ LANGUAGE plpgsql;

-- Function to analyze writing sample and update style profile
CREATE OR REPLACE FUNCTION analyze_writing_sample(
    sample_id_param VARCHAR(255),
    analysis_results_param JSONB,
    confidence_score_param FLOAT
)
RETURNS VOID AS $$
DECLARE
    profile_id_val INTEGER;
    user_id_val VARCHAR(255);
BEGIN
    -- Get sample info
    SELECT style_profile_id, user_id INTO profile_id_val, user_id_val
    FROM writing_samples 
    WHERE sample_id = sample_id_param;
    
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Writing sample not found';
    END IF;
    
    -- Update sample analysis status
    UPDATE writing_samples 
    SET 
        is_analyzed = TRUE,
        analysis_results = analysis_results_param,
        updated_at = NOW()
    WHERE sample_id = sample_id_param;
    
    -- Store analysis results
    INSERT INTO style_analysis_results (
        user_id,
        style_profile_id,
        analysis_type,
        analysis_results,
        confidence_score,
        sample_count
    ) VALUES (
        user_id_val,
        profile_id_val,
        'comprehensive',
        analysis_results_param,
        confidence_score_param,
        1
    ) ON CONFLICT (user_id, style_profile_id, analysis_type) 
    DO UPDATE SET
        analysis_results = analysis_results_param,
        confidence_score = confidence_score_param,
        sample_count = style_analysis_results.sample_count + 1,
        updated_at = NOW();
    
    -- Update profile confidence
    PERFORM update_style_confidence(profile_id_val, confidence_score_param);
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- COMMENTS FOR DOCUMENTATION
-- =====================================================

COMMENT ON TABLE user_style_profiles IS 'Stores comprehensive writing style profiles for each user, including characteristics and writing samples';
COMMENT ON TABLE writing_samples IS 'Individual writing samples used for style analysis and learning';
COMMENT ON TABLE style_analysis_results IS 'Detailed analysis results for each style profile, including confidence scores';
COMMENT ON TABLE style_templates IS 'Pre-built style templates for different use cases and industries';
COMMENT ON TABLE user_style_preferences IS 'User preferences for style generation and content creation';
COMMENT ON TABLE style_usage_tracking IS 'Tracks usage of styles in post generation for analytics and improvement';
COMMENT ON TABLE style_learning_data IS 'Stores data for continuous style learning and improvement';

COMMENT ON COLUMN user_style_profiles.style_characteristics IS 'JSON object containing analyzed writing style characteristics';
COMMENT ON COLUMN user_style_profiles.writing_samples IS 'Array of writing samples with metadata used for style analysis';
COMMENT ON COLUMN user_style_profiles.analysis_confidence IS 'Confidence score (0.0-1.0) for the style analysis accuracy';
COMMENT ON COLUMN style_analysis_results.analysis_type IS 'Type of analysis performed: tone, structure, vocabulary, sentiment, etc.';
COMMENT ON COLUMN style_usage_tracking.generation_parameters IS 'Parameters used during post generation with this style';
COMMENT ON COLUMN style_learning_data.user_corrections IS 'User corrections to generated content for learning purposes';

-- =====================================================
-- SCHEMA SUMMARY
-- =====================================================

-- This schema provides a comprehensive foundation for writing style analysis:
-- 
-- CORE TABLES:
-- 1. user_style_profiles - Main style profiles with characteristics
-- 2. writing_samples - Individual writing samples for analysis
-- 3. style_analysis_results - Detailed analysis results
-- 4. style_templates - Pre-built style templates
-- 5. user_style_preferences - User generation preferences
-- 6. style_usage_tracking - Usage analytics and feedback
-- 7. style_learning_data - Continuous learning data
--
-- KEY FEATURES:
-- - JSONB storage for flexible style characteristics
-- - Comprehensive indexing for performance
-- - Automatic timestamp management with triggers
-- - Data validation with constraints
-- - Helper functions for common operations
-- - Sample data for testing and examples
--
-- USAGE EXAMPLES:
-- - Get user's active style: SELECT * FROM get_user_active_style('user123');
-- - Create profile from template: SELECT create_style_profile_from_template('user123', 'professional_executive');
-- - Get recommended templates: SELECT * FROM get_recommended_templates('technology', 'senior');
-- - Analyze writing sample: SELECT analyze_writing_sample('sample123', '{"tone": "professional"}', 0.85);
--
-- NEXT STEPS:
-- 1. Run this schema in your Supabase database
-- 2. Build the style analysis engine (NLP processing)
-- 3. Create API endpoints for style management
-- 4. Build frontend components for style collection
-- 5. Integrate with existing post generation system
