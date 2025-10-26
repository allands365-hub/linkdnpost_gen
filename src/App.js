import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import './App.css';
import StyleManager from './components/StyleManager';

const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [context, setContext] = useState('');
  const [stylePreference, setStylePreference] = useState('professional');
  const [generatedPost, setGeneratedPost] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [postHistory, setPostHistory] = useState([]);
  const [userId] = useState('user_' + Math.random().toString(36).substr(2, 9));
  const [styleProfile, setStyleProfile] = useState(null);
  const [usePersonalStyle, setUsePersonalStyle] = useState(false);
  const [showStyleManager, setShowStyleManager] = useState(false);

  const fetchPostHistory = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/posts/${userId}`);
      setPostHistory(response.data);
    } catch (error) {
      console.error('Error fetching post history:', error);
    }
  }, [userId]);

  useEffect(() => {
    fetchPostHistory();
  }, [fetchPostHistory]);

  const generatePost = async () => {
    if (!context.trim()) {
      alert('Please enter some context for your LinkedIn post');
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/generate-post`, {
        context: context,
        user_id: userId,
        style_preference: stylePreference,
        use_personal_style: usePersonalStyle && !!styleProfile
      });

      setGeneratedPost(response.data.content);
      fetchPostHistory(); // Refresh history
    } catch (error) {
      console.error('Error generating post:', error);
      alert('Error generating post. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(generatedPost);
    alert('Post copied to clipboard!');
  };

  const clearForm = () => {
    setContext('');
    setGeneratedPost('');
  };

  const handleStyleProfileChange = (profile) => {
    setStyleProfile(profile);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🚀 LinkedIn Post Generator</h1>
        <p>AI-powered content creation for your professional network</p>
      </header>

      <main className="App-main">
        {/* Style Management Section */}
        <div className="style-section">
          <div className="style-section-header">
            <h2>🎨 Personal Style Management</h2>
            <p>Create and manage your personal writing style for AI-powered content generation</p>
            <div className="style-status">
              {styleProfile ? (
                <div className="style-status-active">
                  <span className="status-indicator active"></span>
                  <span>Active Style: {styleProfile.profile_name}</span>
                  <span className="confidence-badge">
                    {(styleProfile.analysis_confidence * 100).toFixed(1)}% confidence
                  </span>
                </div>
              ) : (
                <div className="style-status-inactive">
                  <span className="status-indicator inactive"></span>
                  <span>No personal style profile</span>
                </div>
              )}
            </div>
            <button 
              className="manage-style-btn"
              onClick={() => setShowStyleManager(!showStyleManager)}
            >
              {showStyleManager ? 'Hide Style Manager' : 'Manage My Style'}
            </button>
          </div>
          
          {showStyleManager && (
            <StyleManager 
              userId={userId} 
              onStyleProfileChange={handleStyleProfileChange}
            />
          )}
        </div>

        <div className="generator-section">
          <div className="input-section">
            <h2>Create Your LinkedIn Post</h2>
            
            <div className="form-group">
              <label htmlFor="style">Post Style:</label>
              <select
                id="style"
                value={stylePreference}
                onChange={(e) => setStylePreference(e.target.value)}
                className="style-select"
                disabled={usePersonalStyle}
              >
                <option value="professional">Professional</option>
                <option value="casual">Casual</option>
                <option value="technical">Technical</option>
                <option value="inspirational">Inspirational</option>
              </select>
            </div>

            {styleProfile && (
              <div className="form-group">
                <label className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={usePersonalStyle}
                    onChange={(e) => setUsePersonalStyle(e.target.checked)}
                  />
                  <span className="checkbox-text">
                    Use my personal writing style
                    <span className="checkbox-subtext">
                      (Overrides style selection above)
                    </span>
                  </span>
                </label>
              </div>
            )}

            <div className="form-group">
              <label htmlFor="context">Context for your post:</label>
              <textarea
                id="context"
                value={context}
                onChange={(e) => setContext(e.target.value)}
                placeholder="Describe what you want to post about... (e.g., 'I just completed a major project at work and learned valuable lessons about teamwork and leadership')"
                className="context-input"
                rows="4"
              />
            </div>

            <div className="button-group">
              <button
                onClick={generatePost}
                disabled={isLoading}
                className="generate-btn"
              >
                {isLoading ? 'Generating...' : 'Generate Post'}
              </button>
              <button
                onClick={clearForm}
                className="clear-btn"
              >
                Clear
              </button>
            </div>
          </div>

          {generatedPost && (
            <div className="output-section">
              <h3>Generated LinkedIn Post:</h3>
              <div className="post-output">
                <pre>{generatedPost}</pre>
                <button onClick={copyToClipboard} className="copy-btn">
                  📋 Copy to Clipboard
                </button>
              </div>
            </div>
          )}
        </div>

        {postHistory.length > 0 && (
          <div className="history-section">
            <h2>Your Post History</h2>
            <div className="history-list">
              {postHistory.map((post) => (
                <div key={post.post_id} className="history-item">
                  <div className="history-context">
                    <strong>Context:</strong> {post.context}
                  </div>
                  <div className="history-post">
                    <strong>Generated Post:</strong>
                    <pre>{post.generated_post}</pre>
                  </div>
                  <div className="history-date">
                    {new Date(post.created_at).toLocaleString()}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      <footer className="App-footer">
        <p>Powered by AI • Built with React & FastAPI</p>
      </footer>
    </div>
  );
}

export default App;
