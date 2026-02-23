import React, { useState, useEffect, useRef } from 'react';

const EMPTY_FORM = { heading: '', paragraph: '', status: 'enable', logo: null };

export default function AdminModal({ item, onClose, onSave, saving }) {
  const [form, setForm] = useState(EMPTY_FORM);
  const [fileName, setFileName] = useState('');
  const fileRef = useRef();

  useEffect(() => {
    if (item) {
      setForm({
        heading: item.heading || '',
        paragraph: item.paragraph || '',
        status: item.status || 'enable',
        logo: null,
      });
      setFileName('');
    } else {
      setForm(EMPTY_FORM);
      setFileName('');
    }
  }, [item]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((f) => ({ ...f, [name]: value }));
  };

  const handleFile = (e) => {
    const file = e.target.files[0];
    if (file) {
      setForm((f) => ({ ...f, logo: file }));
      setFileName(file.name);
    }
  };

  const handleSubmit = () => {
    if (!form.heading.trim()) {
      alert('Heading is required.');
      return;
    }
    const fd = new FormData();
    fd.append('heading', form.heading);
    fd.append('paragraph', form.paragraph);
    fd.append('status', form.status);
    if (form.logo) fd.append('logo', form.logo);
    onSave(fd);
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-box" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title">
            {item ? 'Edit Integration' : 'Add Integration'}
          </div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>

        <div className="form-group">
          <label className="form-label">Heading *</label>
          <input
            className="form-input"
            name="heading"
            value={form.heading}
            onChange={handleChange}
            placeholder="e.g. Stripe Payments"
          />
        </div>

        <div className="form-group">
          <label className="form-label">Description</label>
          <textarea
            className="form-textarea"
            name="paragraph"
            value={form.paragraph}
            onChange={handleChange}
            placeholder="Describe what this integration does..."
          />
        </div>

        <div className="form-group">
          <label className="form-label">Status</label>
          <select
            className="form-select"
            name="status"
            value={form.status}
            onChange={handleChange}
          >
            <option value="enable">Enable (available to users)</option>
            <option value="active">Active (subscribed)</option>
            <option value="deactive">Deactive (unsubscribed)</option>
          </select>
        </div>

        <div className="form-group">
          <label className="form-label">Logo Image</label>
          {item?.logo_url && !form.logo && (
            <div className="current-logo-preview">
              <img src={item.logo_url} alt="current" />
              <span>Current logo (upload new to replace)</span>
            </div>
          )}
          <input
            ref={fileRef}
            type="file"
            accept="image/*"
            className="form-file-input"
            onChange={handleFile}
            id="logo-upload"
          />
          <label htmlFor="logo-upload" className="form-file-label" style={{ marginTop: item?.logo_url ? '0.5rem' : '0' }}>
            {fileName ? `📎 ${fileName}` : '📂 Click to upload image'}
          </label>
        </div>

        <div className="modal-actions">
          <button className="btn btn-ghost" onClick={onClose} disabled={saving}>
            Cancel
          </button>
          <button className="btn btn-primary" onClick={handleSubmit} disabled={saving}>
            {saving ? 'Saving...' : item ? 'Update' : 'Create'}
          </button>
        </div>
      </div>
    </div>
  );
}
