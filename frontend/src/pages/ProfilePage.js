import React, { useState, useEffect } from 'react';
import { getProfile, updateProfile, logout } from '../api/auth';
import '../styles/auth.css'; // reusing some styles

export default function ProfilePage({ userProfile, onProfileUpdated, onLogout }) {
  const [keys, setKeys] = useState({});
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');
  const [logoFile, setLogoFile] = useState(null);

  useEffect(() => {
    async function loadData() {
      try {
        const data = await getProfile();
        setKeys(data.platform_keys || {});
        onProfileUpdated && onProfileUpdated(data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const handleChange = (e) => {
    setKeys({ ...keys, [e.target.name]: e.target.value });
  };

  const handleSaveKeys = async (e) => {
    e.preventDefault();
    setMessage('');
    try {
      const formData = new FormData();
      formData.append('platform_keys', JSON.stringify(keys));
      const updatedProfile = await updateProfile(formData);
      onProfileUpdated && onProfileUpdated(updatedProfile);
      setMessage('Keys saved successfully!');
    } catch (err) {
      setMessage('Failed to save keys.');
    }
  };

  const handleSaveLogo = async (e) => {
    e.preventDefault();
    if (!logoFile) return;
    setMessage('');
    try {
      const formData = new FormData();
      formData.append('agency_logo', logoFile);
      const updatedProfile = await updateProfile(formData);
      onProfileUpdated && onProfileUpdated(updatedProfile);
      setLogoFile(null);
      setMessage('Agency logo updated successfully!');
    } catch (err) {
      setMessage('Failed to update logo.');
    }
  };

  const handleLogoutClick = () => {
    logout();
    onLogout();
  };

  const keyFields = [
    { name: 'OPENAI_API_KEY', label: 'OpenAI API Key' },
    { name: 'META_ACCESS_TOKEN', label: 'Meta Access Token' },
    { name: 'META_PAGE_ID', label: 'Meta Page ID' },
    { name: 'THREAD_ACCESS_TOKEN', label: 'Threads Access Token' },
    { name: 'LINKEDIN_CLIENT_ID', label: 'LinkedIn Client ID' },
    { name: 'SLACK_BOT_USER_OAUTH_TOKEN', label: 'Slack Bot Token' },
    { name: 'TAVILY_API_KEY', label: 'Tavily API Key' },
    { name: 'GOOGLE_API_KEY', label: 'Google API Key' },
    { name: 'DROPBOX_ACCESS_TOKEN', label: 'Dropbox Access Token' },
  ];

  if (loading) return <div>Loading...</div>;

  return (
    <div className="auth-container" style={{ alignItems: 'flex-start', paddingTop: '40px', paddingBottom: '40px' }}>
      
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', width: '100%', maxWidth: '600px' }}>
        {/* Section 1: User Identity */}
        <div className="auth-card" style={{ maxWidth: '100%' }}>
          <h2>Profile Settings</h2>
          <p style={{ color: '#666', marginBottom: '15px' }}>
            Logged in as <strong>{userProfile?.username}</strong> 
            {userProfile?.email && <span> ({userProfile.email})</span>}
          </p>

          <form onSubmit={handleSaveLogo} style={{ display: 'flex', alignItems: 'flex-end', gap: '1rem', background: 'var(--color-tab-bg)', padding: '1rem', borderRadius: 12 }}>
            <div style={{ flex: 1 }}>
              <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, color: 'var(--color-heading)', marginBottom: '0.4rem' }}>Update Agency Logo</label>
              <input 
                type="file" 
                accept="image/*"
                onChange={e => setLogoFile(e.target.files[0])} 
                style={{ width: '100%', border: '1px solid var(--color-border)', padding: '0.4rem', borderRadius: '8px', background: 'white' }}
              />
            </div>
            <button 
              type="submit" 
              className="auth-btn" 
              disabled={!logoFile}
              style={{ width: 'auto', padding: '0.55rem 1.25rem', marginTop: 0, opacity: logoFile ? 1 : 0.6 }}
            >
              Upload
            </button>
          </form>
        </div>

        {/* Section 2: Platform Keys */}
        <div className="auth-card" style={{ maxWidth: '100%' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h2>Platform API Keys</h2>
          </div>
          <p style={{ color: '#666', marginBottom: '20px' }}>
            These keys are used by your AI employees to perform tasks on your behalf.
          </p>
          
          {message && <div className={message.includes('success') ? "auth-error" : "auth-error"} style={message.includes('success') ? {backgroundColor: '#dff0d8', color: '#3c763d'} : {}}>{message}</div>}

          <form onSubmit={handleSaveKeys}>
            {keyFields.map((field) => (
              <div className="form-group" key={field.name}>
                <label>{field.label}</label>
                <input
                  type="text"
                  name={field.name}
                  value={keys[field.name] || ''}
                  onChange={handleChange}
                  placeholder={`Enter ${field.label}`}
                />
              </div>
            ))}
            <button type="submit" className="auth-btn" style={{ backgroundColor: '#28a745' }}>Save Connectors</button>
          </form>
        </div>
      </div>
    </div>
  );
}
