-- Create the linkedin_posts table
CREATE TABLE IF NOT EXISTS linkedin_posts (
    id SERIAL PRIMARY KEY,
    post_id VARCHAR(255) UNIQUE NOT NULL,
    context TEXT NOT NULL,
    generated_post TEXT NOT NULL,
    user_id VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create an index on user_id for faster queries
CREATE INDEX IF NOT EXISTS idx_linkedin_posts_user_id ON linkedin_posts(user_id);

-- Create an index on created_at for ordering
CREATE INDEX IF NOT EXISTS idx_linkedin_posts_created_at ON linkedin_posts(created_at);

-- Create a function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create a trigger to automatically update the updated_at column
CREATE TRIGGER update_linkedin_posts_updated_at 
    BEFORE UPDATE ON linkedin_posts 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Insert some sample data (optional)
INSERT INTO linkedin_posts (post_id, context, generated_post, user_id) VALUES
('sample_1', 'I just completed a major project at work', 'Excited to share that I just wrapped up a challenging project that taught me invaluable lessons about teamwork and perseverance. The journey wasn''t always smooth, but every obstacle became an opportunity to grow. What''s the most important lesson you''ve learned from a recent project? #ProfessionalGrowth #Teamwork #ProjectManagement', 'sample_user'),
('sample_2', 'Starting a new role in tech', 'Thrilled to announce that I''m starting a new chapter in my career! After months of preparation and countless interviews, I''m excited to join an amazing team where I can contribute to innovative solutions. Grateful for the support of mentors and colleagues who believed in my potential. Here''s to new beginnings! 🚀 #NewJob #TechCareer #Gratitude', 'sample_user')
ON CONFLICT (post_id) DO NOTHING;
