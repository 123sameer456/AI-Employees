import React, { useState } from 'react';

export default function ConnectModal({ item, onClose, onConnect }) {
  const [activeTab, setActiveTab] = useState('oauth');

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div
        className="modal-box"
        style={{ maxWidth: '520px' }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div className="card-logo" style={{ width: 40, height: 40, fontSize: '1.2rem' }}>
              {item.logo_url ? <img src={item.logo_url} alt={item.heading} /> : '🔌'}
            </div>
            <div>
              <div className="modal-title" style={{ marginBottom: 0 }}>
                Connect {item.heading}
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--color-text)', marginTop: '2px' }}>
                Choose how you want to connect
              </div>
            </div>
          </div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>

        {/* Method Tabs */}
        <div className="tabs-container" style={{ marginBottom: '1.5rem' }}>
          <button
            className={`tab-btn ${activeTab === 'oauth' ? 'active' : ''}`}
            onClick={() => setActiveTab('oauth')}
          >
            🔗 OAuth
          </button>
          <button
            className={`tab-btn ${activeTab === 'apikey' ? 'active' : ''}`}
            onClick={() => setActiveTab('apikey')}
          >
            🔑 API Key
          </button>
          <button
            className={`tab-btn ${activeTab === 'webhook' ? 'active' : ''}`}
            onClick={() => setActiveTab('webhook')}
          >
            🪝 Webhook
          </button>
        </div>

        {/* OAuth Tab */}
        {activeTab === 'oauth' && (
          <div>
            <div
              style={{
                background: 'var(--color-card)',
                border: '1.5px solid var(--color-border)',
                borderRadius: '12px',
                padding: '1.25rem',
                marginBottom: '1.25rem',
                textAlign: 'center',
              }}
            >
              <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🔐</div>
              <div style={{ fontWeight: 600, color: 'var(--color-heading)', marginBottom: '0.3rem' }}>
                Connect with Google
              </div>
              <div style={{ fontSize: '0.85rem', color: 'var(--color-text)' }}>
                Securely authorize access using your Google account
              </div>
              <button
                className="btn btn-primary"
                style={{
                  marginTop: '1rem',
                  width: '100%',
                  justifyContent: 'center',
                  gap: '0.5rem',
                  padding: '0.65rem',
                }}
              >
                <img
                  src="https://www.google.com/favicon.ico"
                  alt="G"
                  style={{ width: 16, height: 16 }}
                />
                Sign in with Google
              </button>
            </div>

            <div className="form-group">
              <label className="form-label">Redirect URI (auto-configured)</label>
              <input
                className="form-input"
                readOnly
                value="https://your-app.com/oauth/callback"
                style={{ background: 'var(--color-card)', color: 'var(--color-text)' }}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Permissions Requested</label>
              <div
                style={{
                  display: 'flex',
                  flexWrap: 'wrap',
                  gap: '0.5rem',
                  marginTop: '0.25rem',
                }}
              >
                {['Read Profile', 'Read Email', 'Manage Files'].map((p) => (
                  <span
                    key={p}
                    style={{
                      padding: '0.25rem 0.75rem',
                      background: 'var(--color-tab-bg)',
                      borderRadius: '20px',
                      fontSize: '0.78rem',
                      color: 'var(--color-primary)',
                      fontWeight: 600,
                    }}
                  >
                    {p}
                  </span>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* API Key Tab */}
        {activeTab === 'apikey' && (
          <div>
            <div className="form-group">
              <label className="form-label">API Key</label>
              <input
                className="form-input"
                type="password"
                placeholder="sk-••••••••••••••••••••••••"
              />
            </div>
            <div className="form-group">
              <label className="form-label">API Secret</label>
              <input
                className="form-input"
                type="password"
                placeholder="Enter your API secret"
              />
            </div>
            <div className="form-group">
              <label className="form-label">Environment</label>
              <select className="form-select">
                <option>Production</option>
                <option>Sandbox</option>
                <option>Development</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Base URL (optional)</label>
              <input
                className="form-input"
                placeholder="https://api.example.com/v1"
              />
            </div>
            <div
              style={{
                background: 'rgba(123,184,245,0.1)',
                border: '1.5px solid rgba(123,184,245,0.35)',
                borderRadius: '10px',
                padding: '0.85rem 1rem',
                fontSize: '0.82rem',
                color: '#1F6FB5',
                marginTop: '0.25rem',
              }}
            >
              💡 Your API key is encrypted and stored securely. We never expose it in logs.
            </div>
          </div>
        )}

        {/* Webhook Tab */}
        {activeTab === 'webhook' && (
          <div>
            <div className="form-group">
              <label className="form-label">Your Webhook URL</label>
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <input
                  className="form-input"
                  readOnly
                  value="https://your-app.com/webhooks/incoming"
                  style={{ background: 'var(--color-card)' }}
                />
                <button
                  className="btn btn-ghost"
                  style={{ flexShrink: 0 }}
                  onClick={() => navigator.clipboard?.writeText('https://your-app.com/webhooks/incoming')}
                >
                  Copy
                </button>
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--color-text)', marginTop: '0.4rem' }}>
                Paste this URL into the {item.heading} dashboard under Webhooks.
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Webhook Secret (from provider)</label>
              <input className="form-input" type="password" placeholder="whsec_••••••••••••••••" />
            </div>

            <div className="form-group">
              <label className="form-label">Listen for events</label>
              {['payment.completed', 'user.created', 'subscription.updated', 'order.failed'].map((ev) => (
                <label
                  key={ev}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.6rem',
                    marginBottom: '0.5rem',
                    fontSize: '0.88rem',
                    color: 'var(--color-text)',
                    cursor: 'pointer',
                  }}
                >
                  <input type="checkbox" defaultChecked={ev.includes('completed')} />
                  <code style={{ fontSize: '0.82rem', color: 'var(--color-heading)' }}>{ev}</code>
                </label>
              ))}
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="modal-actions">
          <button className="btn btn-ghost" onClick={onClose}>
            Cancel
          </button>
          <button className="btn btn-primary" onClick={onConnect}>
            Connect & Enable →
          </button>
        </div>
      </div>
    </div>
  );
}