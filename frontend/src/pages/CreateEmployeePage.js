import React, { useState, useEffect, useRef } from 'react';
import { createEmployee } from '../api/employees';
import { getIntegrations } from '../api/integrations';

const POSITIONS = [
  { value: 'intern',   label: 'Intern' },
  { value: 'jr',       label: 'Junior' },
  { value: 'sr',       label: 'Senior' },
  { value: 'tl',       label: 'Team Lead' },
  { value: 'manager',  label: 'Manager' },
  { value: 'hod',      label: 'Head of Department' },
];

const AI_MODELS = [
  { value: 'openai-4o-mini',    label: 'OpenAI GPT-4o Mini',  icon: '🟢' },
  { value: 'gemini-2.5-pro',    label: 'Gemini 2.5 Pro',      icon: '🔵' },
  { value: 'claude-sonnet-4.6', label: 'Claude Sonnet 4.6',   icon: '🟠' },
];

const EMPTY = {
  name: '',
  job_title: '',
  job_description: '',
  position: '',
  ai_model: '',
  photo: null,
  integration_ids: [],
};

function Toast({ message, type, onDone }) {
  useEffect(() => {
    const t = setTimeout(onDone, 2800);
    return () => clearTimeout(t);
  }, [onDone]);
  return <div className={`toast ${type}`}>{message}</div>;
}

export default function CreateEmployeePage({ onNavigate }) {
  const [form, setForm]                 = useState(EMPTY);
  const [activeIntegrations, setActiveIntegrations] = useState([]);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [photoPreview, setPhotoPreview] = useState(null);
  const [saving, setSaving]             = useState(false);
  const [toast, setToast]               = useState(null);
  const fileRef  = useRef();
  const dropRef  = useRef();

  // Load active integrations for the dropdown
  useEffect(() => {
    getIntegrations({ status: 'active' })
      .then((res) => setActiveIntegrations(res.data.results ?? res.data))
      .catch(() => {});
  }, []);

  // Close dropdown on outside click
  useEffect(() => {
    const handler = (e) => {
      if (dropRef.current && !dropRef.current.contains(e.target)) {
        setDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  const notify = (message, type = 'success') => setToast({ message, type });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((f) => ({ ...f, [name]: value }));
  };

  const handlePhoto = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setForm((f) => ({ ...f, photo: file }));
    setPhotoPreview(URL.createObjectURL(file));
  };

  const toggleIntegration = (id) => {
    setForm((f) => ({
      ...f,
      integration_ids: f.integration_ids.includes(id)
        ? f.integration_ids.filter((x) => x !== id)
        : [...f.integration_ids, id],
    }));
  };

  const selectedIntegrationLabels = activeIntegrations
    .filter((i) => form.integration_ids.includes(i.id))
    .map((i) => i.heading);

  const handleSubmit = async () => {
    if (!form.name.trim())        return notify('Employee name is required.', 'error');
    if (!form.job_title.trim())   return notify('Job title is required.', 'error');
    if (!form.position)           return notify('Please select a position.', 'error');
    if (!form.ai_model)           return notify('Please select an AI model.', 'error');

    setSaving(true);
    try {
      const fd = new FormData();
      fd.append('name',            form.name);
      fd.append('job_title',       form.job_title);
      fd.append('job_description', form.job_description);
      fd.append('position',        form.position);
      fd.append('ai_model',        form.ai_model);
      if (form.photo) fd.append('photo', form.photo);
      form.integration_ids.forEach((id) => fd.append('integration_ids', id));

      await createEmployee(fd);
      notify('AI Employee hired successfully! 🎉');
      setForm(EMPTY);
      setPhotoPreview(null);
      setTimeout(() => onNavigate('employees'), 1500);
    } catch (err) {
      notify('Failed to create employee. Please try again.', 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="page-container" style={{ maxWidth: 780 }}>
      {toast && <Toast message={toast.message} type={toast.type} onDone={() => setToast(null)} />}

      {/* Page Header */}
      <div className="page-header" style={{ marginBottom: '2rem' }}>
        <div>
          <h1 className="page-title">Create AI Employee</h1>
          <p className="page-subtitle">Configure and hire your AI team member</p>
        </div>
        <button className="btn btn-ghost" onClick={() => onNavigate('employees')}>
          ← All Employees
        </button>
      </div>

      <div style={{
        background: 'white',
        border: '1.5px solid var(--color-border)',
        borderRadius: 20,
        padding: '2rem',
        boxShadow: 'var(--shadow-card)',
      }}>

        {/* Photo upload + name row */}
        <div style={{ display: 'flex', gap: '1.5rem', alignItems: 'flex-start', marginBottom: '1.5rem' }}>
          {/* Photo */}
          <div style={{ flexShrink: 0 }}>
            <div
              onClick={() => fileRef.current.click()}
              style={{
                width: 100, height: 100,
                borderRadius: '50%',
                border: '2px dashed var(--color-border)',
                background: 'var(--color-card)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                cursor: 'pointer', overflow: 'hidden',
                transition: 'var(--transition)',
                fontSize: photoPreview ? 0 : '2rem',
              }}
              onMouseEnter={(e) => e.currentTarget.style.borderColor = 'var(--color-primary)'}
              onMouseLeave={(e) => e.currentTarget.style.borderColor = 'var(--color-border)'}
            >
              {photoPreview
                ? <img src={photoPreview} alt="preview" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                : '👤'}
            </div>
            <input ref={fileRef} type="file" accept="image/*" style={{ display: 'none' }} onChange={handlePhoto} />
            <div style={{ textAlign: 'center', marginTop: '0.4rem', fontSize: '0.75rem', color: 'var(--color-text)' }}>
              Upload Photo
            </div>
          </div>

          {/* Name + Title */}
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div className="form-group" style={{ margin: 0 }}>
              <label className="form-label">Employee Name *</label>
              <input
                className="form-input"
                name="name"
                value={form.name}
                onChange={handleChange}
                placeholder="e.g. Alex Carter"
              />
            </div>
            <div className="form-group" style={{ margin: 0 }}>
              <label className="form-label">Job Title *</label>
              <input
                className="form-input"
                name="job_title"
                value={form.job_title}
                onChange={handleChange}
                placeholder="e.g. Customer Support Specialist"
              />
            </div>
          </div>
        </div>

        {/* Job Description */}
        <div className="form-group">
          <label className="form-label">Job Description</label>
          <textarea
            className="form-textarea"
            name="job_description"
            value={form.job_description}
            onChange={handleChange}
            placeholder="Describe the responsibilities and tasks this AI employee will handle..."
            style={{ minHeight: 110 }}
          />
        </div>

        {/* Position + AI Model */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          <div className="form-group">
            <label className="form-label">Position *</label>
            <select
              className="form-select"
              name="position"
              value={form.position}
              onChange={handleChange}
            >
              <option value="">Select position...</option>
              {POSITIONS.map((p) => (
                <option key={p.value} value={p.value}>{p.label}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">AI Model *</label>
            <select
              className="form-select"
              name="ai_model"
              value={form.ai_model}
              onChange={handleChange}
            >
              <option value="">Select AI model...</option>
              {AI_MODELS.map((m) => (
                <option key={m.value} value={m.value}>{m.icon} {m.label}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Integrations multi-select dropdown */}
        <div className="form-group" style={{ position: 'relative' }} ref={dropRef}>
          <label className="form-label">Allowed Integrations</label>
          <div
            onClick={() => setDropdownOpen((o) => !o)}
            style={{
              padding: '0.65rem 1rem',
              border: `1.5px solid ${dropdownOpen ? 'var(--color-primary)' : 'var(--color-border)'}`,
              borderRadius: 10,
              cursor: 'pointer',
              background: 'white',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              transition: 'var(--transition)',
              boxShadow: dropdownOpen ? '0 0 0 3px rgba(108,127,216,0.12)' : 'none',
              userSelect: 'none',
              minHeight: 46,
            }}
          >
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', flex: 1 }}>
              {selectedIntegrationLabels.length === 0 ? (
                <span style={{ color: '#aab0cc', fontSize: '0.9rem' }}>
                  Select integrations this employee can use...
                </span>
              ) : (
                selectedIntegrationLabels.map((label) => (
                  <span key={label} style={{
                    background: 'var(--color-tab-bg)',
                    color: 'var(--color-primary)',
                    padding: '0.2rem 0.65rem',
                    borderRadius: 20,
                    fontSize: '0.78rem',
                    fontWeight: 600,
                  }}>
                    {label}
                  </span>
                ))
              )}
            </div>
            <span style={{ marginLeft: '0.5rem', color: 'var(--color-text)', fontSize: '0.85rem' }}>
              {dropdownOpen ? '▲' : '▼'}
            </span>
          </div>

          {dropdownOpen && (
            <div style={{
              position: 'absolute',
              top: '100%',
              left: 0, right: 0,
              zIndex: 200,
              background: 'white',
              border: '1.5px solid var(--color-border)',
              borderRadius: 12,
              boxShadow: 'var(--shadow-hover)',
              marginTop: 4,
              maxHeight: 220,
              overflowY: 'auto',
            }}>
              {activeIntegrations.length === 0 ? (
                <div style={{ padding: '1.25rem', textAlign: 'center', color: 'var(--color-text)', fontSize: '0.88rem' }}>
                  No active integrations found.<br />
                  <span style={{ fontSize: '0.8rem' }}>Enable integrations first from the User View.</span>
                </div>
              ) : (
                activeIntegrations.map((intg) => {
                  const checked = form.integration_ids.includes(intg.id);
                  return (
                    <label
                      key={intg.id}
                      onClick={() => toggleIntegration(intg.id)}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        padding: '0.7rem 1rem',
                        cursor: 'pointer',
                        background: checked ? 'var(--color-card)' : 'transparent',
                        transition: 'background 0.15s',
                        borderBottom: '1px solid var(--color-border)',
                      }}
                      onMouseEnter={(e) => { if (!checked) e.currentTarget.style.background = 'var(--color-card)'; }}
                      onMouseLeave={(e) => { if (!checked) e.currentTarget.style.background = 'transparent'; }}
                    >
                      <div style={{
                        width: 18, height: 18,
                        borderRadius: 5,
                        border: `2px solid ${checked ? 'var(--color-primary)' : 'var(--color-border)'}`,
                        background: checked ? 'var(--color-primary)' : 'white',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        flexShrink: 0, transition: 'all 0.15s',
                      }}>
                        {checked && <span style={{ color: 'white', fontSize: '0.65rem', fontWeight: 700 }}>✓</span>}
                      </div>
                      {intg.logo_url
                        ? <img src={intg.logo_url} alt={intg.heading} style={{ width: 24, height: 24, borderRadius: 6, objectFit: 'cover' }} />
                        : <span style={{ fontSize: '1.1rem' }}>🔌</span>
                      }
                      <span style={{ fontSize: '0.9rem', color: 'var(--color-strong)', fontWeight: checked ? 600 : 400 }}>
                        {intg.heading}
                      </span>
                    </label>
                  );
                })
              )}
            </div>
          )}
        </div>

        {/* Hire Button */}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '1.5rem', paddingTop: '1.5rem', borderTop: '1px solid var(--color-border)' }}>
          <button className="btn btn-ghost" onClick={() => onNavigate('employees')}>
            Cancel
          </button>
          <button
            className="btn btn-primary"
            onClick={handleSubmit}
            disabled={saving}
            style={{ padding: '0.6rem 2rem', fontSize: '1rem' }}
          >
            {saving ? 'Hiring...' : '🚀 Hire Employee'}
          </button>
        </div>
      </div>
    </div>
  );
}
