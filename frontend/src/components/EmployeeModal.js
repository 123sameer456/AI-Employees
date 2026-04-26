import React, { useState, useEffect, useRef } from 'react';
import { updateEmployee, deleteEmployee } from '../api/employees';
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

export default function EmployeeModal({ employee, onClose, onRefresh, onNotify }) {
  const [form, setForm]                 = useState({});
  const [activeIntegrations, setActiveIntegrations] = useState([]);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [photoPreview, setPhotoPreview] = useState(null);
  const [saving, setSaving]             = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const fileRef = useRef();
  const dropRef = useRef();

  useEffect(() => {
    if (!employee) return;
    setForm({
      name:            employee.name,
      job_title:       employee.job_title,
      job_description: employee.job_description,
      position:        employee.position,
      ai_model:        employee.ai_model,
      employment_status: employee.employment_status,
      photo:           null,
      integration_ids: (employee.integrations_detail || []).map((i) => i.id),
    });
    setPhotoPreview(employee.photo_url || null);
    setConfirmDelete(false);
  }, [employee]);

  useEffect(() => {
    getIntegrations({ status: 'active' })
      .then((res) => setActiveIntegrations(res.data.results ?? res.data))
      .catch(() => {});
  }, []);

  useEffect(() => {
    const handler = (e) => {
      if (dropRef.current && !dropRef.current.contains(e.target)) setDropdownOpen(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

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

  const selectedLabels = activeIntegrations
    .filter((i) => form.integration_ids?.includes(i.id))
    .map((i) => i.heading);

  const handleSave = async () => {
    if (!form.name?.trim()) return onNotify('Name is required.', 'error');
    setSaving(true);
    try {
      let payload;
      let isMultipart = false;

      if (form.photo instanceof File) {
        payload = new FormData();
        payload.append('name',              form.name);
        payload.append('job_title',         form.job_title);
        payload.append('job_description',   form.job_description);
        payload.append('position',          form.position);
        payload.append('ai_model',          form.ai_model);
        payload.append('employment_status', form.employment_status);
        payload.append('photo', form.photo);
        if ((form.integration_ids || []).length === 0) {
            payload.append('clear_integrations', 'true');
        } else {
            form.integration_ids.forEach((id) => payload.append('integration_ids', id));
        }
        isMultipart = true;
      } else {
        payload = { ...form, integration_ids: form.integration_ids || [] };
        delete payload.photo;
      }

      await updateEmployee(employee.id, payload, isMultipart);
      onNotify('Employee updated successfully.');
      onRefresh();
      onClose();
    } catch {
      onNotify('Failed to update employee.', 'error');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!confirmDelete) { setConfirmDelete(true); return; }
    setSaving(true);
    try {
      await deleteEmployee(employee.id);
      onNotify('Employee deleted.');
      onRefresh();
      onClose();
    } catch {
      onNotify('Failed to delete.', 'error');
    } finally {
      setSaving(false);
    }
  };

  if (!employee) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div
        className="modal-box"
        style={{ maxWidth: 600, maxHeight: '90vh', overflowY: 'auto' }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div style={{
              width: 44, height: 44, borderRadius: '50%',
              overflow: 'hidden', background: 'var(--color-tab-bg)',
              display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.4rem',
            }}>
              {employee.photo_url
                ? <img src={photoPreview || employee.photo_url} alt={employee.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                : '👤'}
            </div>
            <div>
              <div className="modal-title" style={{ marginBottom: 0 }}>{employee.name}</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--color-text)' }}>{employee.job_title}</div>
            </div>
          </div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>

        {/* Photo upload */}
        <div className="form-group" style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div
            onClick={() => fileRef.current.click()}
            style={{
              width: 72, height: 72, borderRadius: '50%',
              border: '2px dashed var(--color-border)',
              overflow: 'hidden', cursor: 'pointer',
              background: 'var(--color-card)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: '1.6rem', flexShrink: 0,
            }}
          >
            {photoPreview
              ? <img src={photoPreview} alt="preview" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
              : '👤'}
          </div>
          <input ref={fileRef} type="file" accept="image/*" style={{ display: 'none' }} onChange={handlePhoto} />
          <div>
            <button className="btn btn-ghost btn-sm" onClick={() => fileRef.current.click()}>
              Change Photo
            </button>
            <div style={{ fontSize: '0.78rem', color: 'var(--color-text)', marginTop: '0.3rem' }}>
              JPG, PNG or GIF · Max 5MB
            </div>
          </div>
        </div>

        {/* Name + Title */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          <div className="form-group">
            <label className="form-label">Name *</label>
            <input className="form-input" name="name" value={form.name || ''} onChange={handleChange} />
          </div>
          <div className="form-group">
            <label className="form-label">Job Title</label>
            <input className="form-input" name="job_title" value={form.job_title || ''} onChange={handleChange} />
          </div>
        </div>

        {/* JD */}
        <div className="form-group">
          <label className="form-label">Job Description</label>
          <textarea
            className="form-textarea"
            name="job_description"
            value={form.job_description || ''}
            onChange={handleChange}
          />
        </div>

        {/* Position + AI Model + Status */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '1rem' }}>
          <div className="form-group">
            <label className="form-label">Position</label>
            <select className="form-select" name="position" value={form.position || ''} onChange={handleChange}>
              {POSITIONS.map((p) => <option key={p.value} value={p.value}>{p.label}</option>)}
            </select>
          </div>
          <div className="form-group">
            <label className="form-label">AI Model</label>
            <select className="form-select" name="ai_model" value={form.ai_model || ''} onChange={handleChange}>
              {AI_MODELS.map((m) => <option key={m.value} value={m.value}>{m.icon} {m.label}</option>)}
            </select>
          </div>
          <div className="form-group">
            <label className="form-label">Status</label>
            <select className="form-select" name="employment_status" value={form.employment_status || 'hired'} onChange={handleChange}>
              <option value="hired">✅ Hired</option>
              <option value="fired">🔴 Fired</option>
            </select>
          </div>
        </div>

        {/* Integrations */}
        <div className="form-group" style={{ position: 'relative' }} ref={dropRef}>
          <label className="form-label">Allowed Integrations</label>
          <div
            onClick={() => setDropdownOpen((o) => !o)}
            style={{
              padding: '0.65rem 1rem',
              border: `1.5px solid ${dropdownOpen ? 'var(--color-primary)' : 'var(--color-border)'}`,
              borderRadius: 10, cursor: 'pointer', background: 'white',
              display: 'flex', alignItems: 'center', justifyContent: 'space-between',
              minHeight: 44, userSelect: 'none',
            }}
          >
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.3rem', flex: 1 }}>
              {selectedLabels.length === 0
                ? <span style={{ color: '#aab0cc', fontSize: '0.88rem' }}>None selected</span>
                : selectedLabels.map((l) => (
                    <span key={l} style={{
                      background: 'var(--color-tab-bg)', color: 'var(--color-primary)',
                      padding: '0.18rem 0.6rem', borderRadius: 20,
                      fontSize: '0.75rem', fontWeight: 600,
                    }}>{l}</span>
                  ))
              }
            </div>
            <span style={{ color: 'var(--color-text)', fontSize: '0.82rem', marginLeft: '0.5rem' }}>
              {dropdownOpen ? '▲' : '▼'}
            </span>
          </div>

          {dropdownOpen && (
            <div style={{
              position: 'absolute', top: '100%', left: 0, right: 0, zIndex: 300,
              background: 'white', border: '1.5px solid var(--color-border)',
              borderRadius: 12, boxShadow: 'var(--shadow-hover)', marginTop: 4,
              maxHeight: 180, overflowY: 'auto',
            }}>
              {activeIntegrations.length === 0 ? (
                <div style={{ padding: '1rem', textAlign: 'center', color: 'var(--color-text)', fontSize: '0.85rem' }}>
                  No active integrations.
                </div>
              ) : activeIntegrations.map((intg) => {
                const checked = (form.integration_ids || []).includes(intg.id);
                return (
                  <label
                    key={intg.id}
                    onClick={() => toggleIntegration(intg.id)}
                    style={{
                      display: 'flex', alignItems: 'center', gap: '0.7rem',
                      padding: '0.65rem 1rem', cursor: 'pointer',
                      background: checked ? 'var(--color-card)' : 'transparent',
                      borderBottom: '1px solid var(--color-border)',
                    }}
                  >
                    <div style={{
                      width: 17, height: 17, borderRadius: 4, flexShrink: 0,
                      border: `2px solid ${checked ? 'var(--color-primary)' : 'var(--color-border)'}`,
                      background: checked ? 'var(--color-primary)' : 'white',
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                    }}>
                      {checked && <span style={{ color: 'white', fontSize: '0.6rem', fontWeight: 700 }}>✓</span>}
                    </div>
                    {intg.logo_url
                      ? <img src={intg.logo_url} alt="" style={{ width: 22, height: 22, borderRadius: 5, objectFit: 'cover' }} />
                      : <span>🔌</span>
                    }
                    <span style={{ fontSize: '0.88rem', color: 'var(--color-strong)' }}>{intg.heading}</span>
                  </label>
                );
              })}
            </div>
          )}
        </div>

        {/* Actions */}
        <div style={{
          display: 'flex', justifyContent: 'space-between', alignItems: 'center',
          marginTop: '1.5rem', paddingTop: '1.25rem', borderTop: '1px solid var(--color-border)',
        }}>
          <button
            className="btn btn-danger btn-sm"
            onClick={handleDelete}
            disabled={saving}
            style={{ minWidth: 100 }}
          >
            {confirmDelete ? '⚠️ Confirm Delete' : '🗑 Delete'}
          </button>
          {confirmDelete && (
            <button className="btn btn-ghost btn-sm" onClick={() => setConfirmDelete(false)}>
              Cancel
            </button>
          )}
          <div style={{ display: 'flex', gap: '0.75rem', marginLeft: 'auto' }}>
            <button className="btn btn-ghost" onClick={onClose} disabled={saving}>Close</button>
            <button className="btn btn-primary" onClick={handleSave} disabled={saving}>
              {saving ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
