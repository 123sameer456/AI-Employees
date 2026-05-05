import React, { useState } from 'react';

// ── Which integrations need a user-supplied API key, and which env-var to use ──
const KEY_REQUIREMENTS = {
  tavily: { envKey: 'TAVILY_API_KEY', label: 'Tavily API Key', placeholder: 'tvly-...' },
  'search on internet': { envKey: 'TAVILY_API_KEY', label: 'Tavily API Key', placeholder: 'tvly-...' },
};

function getKeyRequirement(heading) {
  const h = (heading || '').toLowerCase();
  for (const [keyword, req] of Object.entries(KEY_REQUIREMENTS)) {
    if (h.includes(keyword)) return req;
  }
  return null;
}

// ── API Key Modal ─────────────────────────────────────────────────────────────
function ApiKeyModal({ integration, keyReq, isEditMode, onSave, onCancel, saving }) {
  const [keyValue, setKeyValue] = useState('');
  const [showKey, setShowKey]   = useState(false);

  const canSave = keyValue.trim().length > 0;

  return (
    <div className="modal-backdrop" onClick={onCancel}>
      <div
        className="modal-box"
        style={{ maxWidth: 440 }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="modal-header" style={{ marginBottom: '1.2rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div style={{
              width: 40, height: 40, borderRadius: 10,
              background: 'rgba(108,127,216,0.15)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: '1.3rem',
            }}>🔑</div>
            <div>
              <h3 style={{ margin: 0, fontSize: '1.05rem', color: 'var(--color-heading)' }}>
                {isEditMode ? 'Update API Key' : 'Enter API Key'}
              </h3>
              <p style={{ margin: '0.2rem 0 0', fontSize: '0.82rem', color: 'var(--color-text)' }}>
                {integration.heading}
              </p>
            </div>
          </div>
        </div>

        {/* Body */}
        <div style={{ marginBottom: '1.4rem' }}>
          <label style={{
            display: 'block', fontSize: '0.83rem', fontWeight: 600,
            color: 'var(--color-text)', marginBottom: '0.45rem',
          }}>
            {keyReq.label}
          </label>

          <div style={{ position: 'relative' }}>
            <input
              id="integration-api-key-input"
              type={showKey ? 'text' : 'password'}
              value={keyValue}
              onChange={(e) => setKeyValue(e.target.value)}
              placeholder={keyReq.placeholder}
              autoFocus
              style={{
                width: '100%', boxSizing: 'border-box',
                padding: '0.65rem 2.8rem 0.65rem 0.9rem',
                borderRadius: 8,
                background: 'var(--color-tab-bg)',
                border: '1.5px solid var(--color-border)',
                color: 'var(--color-heading)',
                fontSize: '0.92rem',
                outline: 'none',
                fontFamily: 'monospace',
                letterSpacing: showKey ? 'normal' : '0.05em',
              }}
            />
            {/* Show / Hide toggle */}
            <button
              type="button"
              onClick={() => setShowKey((v) => !v)}
              style={{
                position: 'absolute', right: 9, top: '50%',
                transform: 'translateY(-50%)',
                background: 'none', border: 'none', cursor: 'pointer',
                fontSize: '1rem', color: 'var(--color-text)', padding: 2,
              }}
              title={showKey ? 'Hide key' : 'Show key'}
            >
              {showKey ? '🙈' : '👁️'}
            </button>
          </div>

          {!canSave && keyValue === '' && (
            <p style={{ fontSize: '0.78rem', color: '#e0a070', margin: '0.4rem 0 0' }}>
              A valid API key is required to enable this integration.
            </p>
          )}
        </div>

        {/* Footer */}
        <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'flex-end' }}>
          <button
            className="btn btn-ghost btn-sm"
            onClick={onCancel}
            disabled={saving}
          >
            Cancel
          </button>
          <button
            className="btn btn-primary btn-sm"
            onClick={() => onSave(keyValue.trim())}
            disabled={!canSave || saving}
            id="integration-key-save-btn"
          >
            {saving ? 'Saving…' : isEditMode ? 'Update Key' : 'Save & Enable'}
          </button>
        </div>
      </div>
    </div>
  );
}

// ── Delete Confirmation Modal ─────────────────────────────────────────────────
function DeleteKeyModal({ integration, onConfirm, onCancel, deleting }) {
  return (
    <div className="modal-backdrop" onClick={onCancel}>
      <div
        className="modal-box"
        style={{ maxWidth: 400 }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ textAlign: 'center', padding: '0.5rem 0 1.2rem' }}>
          <div style={{ fontSize: '2.5rem', marginBottom: '0.6rem' }}>🗑️</div>
          <h3 style={{ margin: '0 0 0.5rem', color: 'var(--color-heading)' }}>Delete API Key?</h3>
          <p style={{ margin: 0, color: 'var(--color-text)', fontSize: '0.88rem' }}>
            This will remove your saved API key for <strong>{integration.heading}</strong>.
            The integration will remain subscribed but inactive until you add a new key.
          </p>
        </div>
        <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'center' }}>
          <button className="btn btn-ghost btn-sm" onClick={onCancel} disabled={deleting}>
            Cancel
          </button>
          <button
            className="btn btn-danger btn-sm"
            onClick={onConfirm}
            disabled={deleting}
          >
            {deleting ? 'Deleting…' : 'Delete Key'}
          </button>
        </div>
      </div>
    </div>
  );
}

// ── Main Card ─────────────────────────────────────────────────────────────────
export default function IntegrationCard({
  item,
  tab,
  onToggle,
  onSaveKey,
  onDeleteKey,
  loading,
  platformKeys = {},
}) {
  const [showKeyModal,    setShowKeyModal]    = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [isEditMode,      setIsEditMode]      = useState(false);
  const [saving,          setSaving]          = useState(false);
  const [deleting,        setDeleting]        = useState(false);

  const keyReq    = getKeyRequirement(item.heading);
  const hasKey    = keyReq ? Boolean(platformKeys[keyReq.envKey]) : true;
  const existingKey = keyReq ? (platformKeys[keyReq.envKey] || '') : '';

  // ── Enable (New Integration tab) ──────────────────────────────────────────
  const handleEnableClick = () => {
    if (keyReq) {
      setIsEditMode(false);
      setShowKeyModal(true);
    } else {
      // No key required — toggle directly
      onToggle(item.id, 'active');
    }
  };

  // Save key then toggle to active (first enable)
  const handleModalSave = async (keyValue) => {
    setSaving(true);
    try {
      await onSaveKey(keyReq.envKey, keyValue, item.id);  // pass integration id
      if (!isEditMode) {
        await onToggle(item.id, 'active');
      }
      setShowKeyModal(false);
    } finally {
      setSaving(false);
    }
  };

  // ── Edit key (Subscribed tab) ─────────────────────────────────────────────
  const handleEditKey = () => {
    setIsEditMode(true);
    setShowKeyModal(true);
  };

  // ── Delete key ────────────────────────────────────────────────────────────
  const handleDeleteConfirm = async () => {
    if (!keyReq) return;
    setDeleting(true);
    try {
      await onDeleteKey(keyReq.envKey);
      setShowDeleteModal(false);
    } finally {
      setDeleting(false);
    }
  };

  // ── Logo ──────────────────────────────────────────────────────────────────
  const logoEl = item.logo_url
    ? <img src={item.logo_url} alt={item.heading} />
    : <span>🔌</span>;

  // ── Footer based on tab ───────────────────────────────────────────────────
  const renderFooter = () => {
    if (tab === 'subscribed') {
      return (
        <div className="card-footer" style={{ flexWrap: 'wrap', gap: '0.5rem' }}>
          <span className={`status-badge ${item.status}`}>{item.status}</span>

          {/* Key status indicator */}
          {keyReq && (
            <span style={{
              fontSize: '0.72rem', fontWeight: 600,
              padding: '0.18rem 0.55rem', borderRadius: 20,
              background: hasKey ? 'rgba(94,207,177,0.13)' : 'rgba(242,122,107,0.13)',
              color: hasKey ? '#1F8C70' : '#C04035',
            }}>
              {hasKey ? '🔑 Key saved' : '⚠️ No key'}
            </span>
          )}

          <div style={{ display: 'flex', gap: '0.4rem', marginLeft: 'auto', flexWrap: 'wrap' }}>
            {/* Edit Key */}
            {keyReq && (
              <button
                className="btn btn-sm"
                style={{
                  background: 'rgba(108,127,216,0.13)',
                  color: 'var(--color-primary)',
                  border: '1px solid rgba(108,127,216,0.3)',
                }}
                disabled={loading || saving}
                onClick={handleEditKey}
                title="Edit API Key"
              >
                ✏️ Edit Key
              </button>
            )}

            {/* Delete Key */}
            {keyReq && hasKey && (
              <button
                className="btn btn-sm"
                style={{
                  background: 'rgba(242,122,107,0.1)',
                  color: '#C04035',
                  border: '1px solid rgba(242,122,107,0.3)',
                }}
                disabled={loading || deleting}
                onClick={() => setShowDeleteModal(true)}
                title="Delete API Key"
              >
                🗑️ Delete Key
              </button>
            )}

            {/* Unsubscribe / Subscribe */}
            {item.status === 'active' && (
              <button
                className="btn btn-danger btn-sm"
                disabled={loading}
                onClick={() => onToggle(item.id, 'deactive')}
              >
                Unsubscribe
              </button>
            )}
            {item.status === 'deactive' && (
              <button
                className="btn btn-success btn-sm"
                disabled={loading}
                onClick={() => onToggle(item.id, 'active')}
              >
                Subscribe
              </button>
            )}
          </div>
        </div>
      );
    }

    // New Integration tab — only 'enable' status cards
    return (
      <div className="card-footer">
        <span className="status-badge enable">Available</span>
        <button
          className="btn btn-info btn-sm"
          disabled={loading}
          onClick={handleEnableClick}
        >
          Enable
        </button>
      </div>
    );
  };

  return (
    <>
      <div className="int-card">
        <div className="card-logo">{logoEl}</div>
        <div className="card-heading">{item.heading}</div>
        <div className="card-paragraph">{item.paragraph}</div>
        {renderFooter()}
      </div>

      {/* API Key Modal */}
      {showKeyModal && keyReq && (
        <ApiKeyModal
          integration={item}
          keyReq={keyReq}
          existingKey={''}  // never expose actual key value from server
          isEditMode={isEditMode}
          onSave={handleModalSave}
          onCancel={() => setShowKeyModal(false)}
          saving={saving}
        />
      )}

      {/* Delete Confirmation Modal */}
      {showDeleteModal && (
        <DeleteKeyModal
          integration={item}
          onConfirm={handleDeleteConfirm}
          onCancel={() => setShowDeleteModal(false)}
          deleting={deleting}
        />
      )}
    </>
  );
}
