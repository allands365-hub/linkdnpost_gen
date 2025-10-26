import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import './StyleManager.css';

const API_BASE_URL = 'http://localhost:8000';

const StyleManager = ({ userId, onStyleProfileChange }) => {
  const [activeTab, setActiveTab] = useState('profile');
  const [styleProfile, setStyleProfile] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState('');
  // const [writingSamples, setWritingSamples] = useState([]);
  const [styleTemplates, setStyleTemplates] = useState([]);
  const [showCreateProfile, setShowCreateProfile] = useState(false);

  // Form states
  const [profileName, setProfileName] = useState('');
  const [industry, setIndustry] = useState('');
  const [experienceLevel, setExperienceLevel] = useState('intermediate');
  const [samples, setSamples] = useState([
    { content: '', content_type: 'linkedin_post', title: '', context: '' }
  ]);

  const fetchStyleProfile = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/style/profiles/${userId}`);
      if (response.data) {
        setStyleProfile(response.data);
        onStyleProfileChange(response.data);
      }
    } catch (error) {
      console.error('Error fetching style profile:', error);
    }
  }, [userId, onStyleProfileChange]);

  useEffect(() => {
    fetchStyleProfile();
    fetchStyleTemplates();
  }, [fetchStyleProfile]);

  const fetchStyleTemplates = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/style/templates?featured_only=true`);
      setStyleTemplates(response.data);
    } catch (error) {
      console.error('Error fetching style templates:', error);
    }
  };

  const createStyleProfile = async () => {
    if (!profileName.trim()) {
      setMessage('Please enter a profile name');
      return;
    }

    const validSamples = samples.filter(sample => sample.content.trim());
    if (validSamples.length === 0) {
      setMessage('Please provide at least one writing sample');
      return;
    }

    setIsLoading(true);
    setMessage('');

    try {
      const response = await axios.post(`${API_BASE_URL}/style/profiles`, {
        profile_name: profileName,
        samples: validSamples,
        industry: industry || null,
        experience_level: experienceLevel
      }, {
        params: { user_id: userId }
      });

      setStyleProfile(response.data);
      onStyleProfileChange(response.data);
      setMessage('Style profile created successfully!');
      setShowCreateProfile(false);
      resetForm();
    } catch (error) {
      console.error('Error creating style profile:', error);
      setMessage('Error creating style profile. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const createProfileFromTemplate = async (templateId, templateName) => {
    setIsLoading(true);
    setMessage('');

    try {
      const response = await axios.post(`${API_BASE_URL}/style/profiles/from-template`, null, {
        params: {
          user_id: userId,
          template_id: templateId,
          profile_name: `${templateName} Style`
        }
      });

      setStyleProfile(response.data);
      onStyleProfileChange(response.data);
      setMessage('Style profile created from template!');
    } catch (error) {
      console.error('Error creating profile from template:', error);
      setMessage('Error creating profile from template. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const addWritingSample = async () => {
    const sample = samples[0];
    if (!sample.content.trim()) {
      setMessage('Please enter a writing sample');
      return;
    }

    setIsLoading(true);
    setMessage('');

    try {
      await axios.post(`${API_BASE_URL}/style/samples`, null, {
        params: {
          user_id: userId,
          content: sample.content,
          content_type: sample.content_type,
          title: sample.title || null,
          context: sample.context || null
        }
      });

      setMessage('Writing sample added successfully!');
      fetchStyleProfile();
      setSamples([{ content: '', content_type: 'linkedin_post', title: '', context: '' }]);
    } catch (error) {
      console.error('Error adding writing sample:', error);
      setMessage('Error adding writing sample. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const analyzeStyle = async () => {
    const validSamples = samples.filter(sample => sample.content.trim());
    if (validSamples.length === 0) {
      setMessage('Please provide at least one writing sample');
      return;
    }

    setIsLoading(true);
    setMessage('');

    try {
      const response = await axios.post(`${API_BASE_URL}/style/analyze`, {
        samples: validSamples,
        user_id: userId
      });

      setMessage(`Style Analysis Complete! Tone: ${response.data.style_characteristics.tone}, Confidence: ${(response.data.analysis_confidence * 100).toFixed(1)}%`);
    } catch (error) {
      console.error('Error analyzing style:', error);
      setMessage('Error analyzing writing style. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const resetForm = () => {
    setProfileName('');
    setIndustry('');
    setExperienceLevel('intermediate');
    setSamples([{ content: '', content_type: 'linkedin_post', title: '', context: '' }]);
  };

  const addSampleField = () => {
    setSamples([...samples, { content: '', content_type: 'linkedin_post', title: '', context: '' }]);
  };

  const updateSample = (index, field, value) => {
    const newSamples = [...samples];
    newSamples[index][field] = value;
    setSamples(newSamples);
  };

  const removeSample = (index) => {
    if (samples.length > 1) {
      setSamples(samples.filter((_, i) => i !== index));
    }
  };

  const renderStyleCharacteristics = (characteristics) => {
    if (!characteristics) return null;

    const keyMetrics = [
      { key: 'tone', label: 'Tone', value: characteristics.tone },
      { key: 'formality_level', label: 'Formality', value: `${(isNaN(characteristics.formality_level) ? 0 : characteristics.formality_level * 100).toFixed(0)}%` },
      { key: 'sentence_length_avg', label: 'Avg Sentence Length', value: `${isNaN(characteristics.sentence_length_avg) ? 0 : characteristics.sentence_length_avg} words` },
      { key: 'vocabulary_complexity', label: 'Vocabulary Complexity', value: `${(isNaN(characteristics.vocabulary_complexity) ? 0 : characteristics.vocabulary_complexity * 100).toFixed(0)}%` },
      { key: 'emoji_usage', label: 'Emoji Usage', value: `${(isNaN(characteristics.emoji_usage) ? 0 : characteristics.emoji_usage * 100).toFixed(1)}%` },
      { key: 'hashtag_usage', label: 'Hashtag Usage', value: `${(isNaN(characteristics.hashtag_usage) ? 0 : characteristics.hashtag_usage * 100).toFixed(1)}%` }
    ];

    return (
      <div className="characteristics-grid">
        {keyMetrics.map(metric => (
          <div key={metric.key} className="characteristic-item">
            <span className="characteristic-label">{metric.label}:</span>
            <span className="characteristic-value">{metric.value}</span>
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className="style-manager">
      <div className="style-manager-header">
        <h2>🎨 Style Management</h2>
        <p>Create and manage your personal writing style for AI-powered content generation</p>
      </div>

      <div className="style-manager-tabs">
        <button 
          className={`tab-button ${activeTab === 'profile' ? 'active' : ''}`}
          onClick={() => setActiveTab('profile')}
        >
          My Style Profile
        </button>
        <button 
          className={`tab-button ${activeTab === 'samples' ? 'active' : ''}`}
          onClick={() => setActiveTab('samples')}
        >
          Writing Samples
        </button>
        <button 
          className={`tab-button ${activeTab === 'templates' ? 'active' : ''}`}
          onClick={() => setActiveTab('templates')}
        >
          Style Templates
        </button>
        <button 
          className={`tab-button ${activeTab === 'analyze' ? 'active' : ''}`}
          onClick={() => setActiveTab('analyze')}
        >
          Analyze Style
        </button>
      </div>

      {message && (
        <div className={`message ${message.includes('Error') ? 'error' : 'success'}`}>
          {message}
        </div>
      )}

      <div className="tab-content">
        {activeTab === 'profile' && (
          <div className="profile-tab">
            {styleProfile ? (
              <div className="profile-display">
                <div className="profile-header">
                  <h3>{styleProfile.profile_name}</h3>
                  <div className="profile-meta">
                    <span className="confidence-badge">
                      Confidence: {(styleProfile.analysis_confidence * 100).toFixed(1)}%
                    </span>
                    <span className="samples-count">
                      {styleProfile.sample_count} samples
                    </span>
                  </div>
                </div>
                
                <div className="profile-details">
                  <div className="profile-info">
                    <p><strong>Industry:</strong> {styleProfile.industry || 'Not specified'}</p>
                    <p><strong>Experience Level:</strong> {styleProfile.experience_level}</p>
                    <p><strong>Created:</strong> {new Date(styleProfile.created_at).toLocaleDateString()}</p>
                  </div>
                  
                  <div className="style-characteristics">
                    <h4>Style Characteristics</h4>
                    {renderStyleCharacteristics(styleProfile.style_characteristics)}
                  </div>
                </div>
              </div>
            ) : (
              <div className="no-profile">
                <h3>No Style Profile Found</h3>
                <p>Create a style profile to personalize your content generation</p>
                <button 
                  className="create-profile-btn"
                  onClick={() => setShowCreateProfile(true)}
                >
                  Create Style Profile
                </button>
              </div>
            )}

            {showCreateProfile && (
              <div className="create-profile-form">
                <h3>Create New Style Profile</h3>
                <div className="form-group">
                  <label>Profile Name:</label>
                  <input
                    type="text"
                    value={profileName}
                    onChange={(e) => setProfileName(e.target.value)}
                    placeholder="e.g., My Professional Style"
                  />
                </div>
                
                <div className="form-row">
                  <div className="form-group">
                    <label>Industry:</label>
                    <select value={industry} onChange={(e) => setIndustry(e.target.value)}>
                      <option value="">Select Industry</option>
                      <option value="technology">Technology</option>
                      <option value="finance">Finance</option>
                      <option value="healthcare">Healthcare</option>
                      <option value="education">Education</option>
                      <option value="consulting">Consulting</option>
                      <option value="marketing">Marketing</option>
                      <option value="other">Other</option>
                    </select>
                  </div>
                  
                  <div className="form-group">
                    <label>Experience Level:</label>
                    <select value={experienceLevel} onChange={(e) => setExperienceLevel(e.target.value)}>
                      <option value="junior">Junior</option>
                      <option value="mid">Mid-level</option>
                      <option value="senior">Senior</option>
                      <option value="executive">Executive</option>
                      <option value="intermediate">Intermediate</option>
                    </select>
                  </div>
                </div>

                <div className="samples-section">
                  <h4>Writing Samples (3-5 recommended)</h4>
                  {samples.map((sample, index) => (
                    <div key={index} className="sample-input">
                      <div className="sample-header">
                        <input
                          type="text"
                          placeholder="Sample title (optional)"
                          value={sample.title}
                          onChange={(e) => updateSample(index, 'title', e.target.value)}
                        />
                        <select
                          value={sample.content_type}
                          onChange={(e) => updateSample(index, 'content_type', e.target.value)}
                        >
                          <option value="linkedin_post">LinkedIn Post</option>
                          <option value="email">Email</option>
                          <option value="article">Article</option>
                          <option value="blog">Blog Post</option>
                          <option value="other">Other</option>
                        </select>
                        {samples.length > 1 && (
                          <button 
                            className="remove-sample-btn"
                            onClick={() => removeSample(index)}
                          >
                            Remove
                          </button>
                        )}
                      </div>
                      <textarea
                        placeholder="Paste your writing sample here..."
                        value={sample.content}
                        onChange={(e) => updateSample(index, 'content', e.target.value)}
                        rows="4"
                      />
                      <input
                        type="text"
                        placeholder="Context (optional)"
                        value={sample.context}
                        onChange={(e) => updateSample(index, 'context', e.target.value)}
                      />
                    </div>
                  ))}
                  
                  <button className="add-sample-btn" onClick={addSampleField}>
                    + Add Another Sample
                  </button>
                </div>

                <div className="form-actions">
                  <button 
                    className="create-btn"
                    onClick={createStyleProfile}
                    disabled={isLoading}
                  >
                    {isLoading ? 'Creating...' : 'Create Profile'}
                  </button>
                  <button 
                    className="cancel-btn"
                    onClick={() => setShowCreateProfile(false)}
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'samples' && (
          <div className="samples-tab">
            <div className="add-sample-section">
              <h3>Add Writing Sample</h3>
              <div className="sample-input">
                <div className="sample-header">
                  <input
                    type="text"
                    placeholder="Sample title (optional)"
                    value={samples[0].title}
                    onChange={(e) => updateSample(0, 'title', e.target.value)}
                  />
                  <select
                    value={samples[0].content_type}
                    onChange={(e) => updateSample(0, 'content_type', e.target.value)}
                  >
                    <option value="linkedin_post">LinkedIn Post</option>
                    <option value="email">Email</option>
                    <option value="article">Article</option>
                    <option value="blog">Blog Post</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <textarea
                  placeholder="Paste your writing sample here..."
                  value={samples[0].content}
                  onChange={(e) => updateSample(0, 'content', e.target.value)}
                  rows="4"
                />
                <input
                  type="text"
                  placeholder="Context (optional)"
                  value={samples[0].context}
                  onChange={(e) => updateSample(0, 'context', e.target.value)}
                />
              </div>
              <button 
                className="add-sample-btn"
                onClick={addWritingSample}
                disabled={isLoading}
              >
                {isLoading ? 'Adding...' : 'Add Sample'}
              </button>
            </div>
          </div>
        )}

        {activeTab === 'templates' && (
          <div className="templates-tab">
            <h3>Style Templates</h3>
            <p>Choose from pre-built style templates to get started quickly</p>
            
            <div className="templates-grid">
              {styleTemplates.map(template => (
                <div key={template.template_id} className="template-card">
                  <h4>{template.template_name}</h4>
                  <p>{template.description}</p>
                  <div className="template-meta">
                    <span className="template-category">{template.category}</span>
                    <span className="template-industry">{template.industry}</span>
                    <span className="template-usage">{template.usage_count} uses</span>
                  </div>
                  <button 
                    className="use-template-btn"
                    onClick={() => createProfileFromTemplate(template.template_id, template.template_name)}
                    disabled={isLoading}
                  >
                    {isLoading ? 'Creating...' : 'Use Template'}
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'analyze' && (
          <div className="analyze-tab">
            <h3>Analyze Writing Style</h3>
            <p>Get instant analysis of your writing style without creating a profile</p>
            
            <div className="analyze-samples">
              {samples.map((sample, index) => (
                <div key={index} className="sample-input">
                  <div className="sample-header">
                    <input
                      type="text"
                      placeholder="Sample title (optional)"
                      value={sample.title}
                      onChange={(e) => updateSample(index, 'title', e.target.value)}
                    />
                    <select
                      value={sample.content_type}
                      onChange={(e) => updateSample(index, 'content_type', e.target.value)}
                    >
                      <option value="linkedin_post">LinkedIn Post</option>
                      <option value="email">Email</option>
                      <option value="article">Article</option>
                      <option value="blog">Blog Post</option>
                      <option value="other">Other</option>
                    </select>
                    {samples.length > 1 && (
                      <button 
                        className="remove-sample-btn"
                        onClick={() => removeSample(index)}
                      >
                        Remove
                      </button>
                    )}
                  </div>
                  <textarea
                    placeholder="Paste your writing sample here..."
                    value={sample.content}
                    onChange={(e) => updateSample(index, 'content', e.target.value)}
                    rows="4"
                  />
                  <input
                    type="text"
                    placeholder="Context (optional)"
                    value={sample.context}
                    onChange={(e) => updateSample(index, 'context', e.target.value)}
                  />
                </div>
              ))}
              
              <button className="add-sample-btn" onClick={addSampleField}>
                + Add Another Sample
              </button>
            </div>
            
            <button 
              className="analyze-btn"
              onClick={analyzeStyle}
              disabled={isLoading}
            >
              {isLoading ? 'Analyzing...' : 'Analyze Style'}
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default StyleManager;
