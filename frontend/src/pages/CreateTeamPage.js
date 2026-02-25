import React, { useState, useEffect, useRef } from 'react';
import { createTeam } from '../api/teams';
import { getEmployees } from '../api/employees';

const LEAD_POSITIONS   = ['tl', 'manager', 'hod'];
const MEMBER_POSITIONS = ['intern', 'jr', 'sr'];  // but TL/manager/HOD also visible per spec
const POSITION_LABELS  = {
  intern: 'Intern', jr: 'Junior', sr: 'Senior',
  tl: 'Team Lead', manager: 'Manager', hod: 'Head of Dept',
};

function Toast({ message, type, onDone }) {
  useEffect(() => { const t = setTimeout(onDone, 2800); return () => clearTimeout(t); }, [onDone]);
  return <div className={`toast ${type}`}>{message}</div>;
}

// Reusable multi-select employee dropdown
function EmployeeDropdown({ label, employees, selected, onChange, placeholder, dropKey }) {
  const [open, setOpen] = useState(false);
  const ref = useRef();

  useEffect(() => {
    const h = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false); };
    document.addEventListener('mousedown', h);
    return () => document.removeEventListener('mousedown', h);
  }, []);

  const selectedItems = employees.filter((e) => selected.includes(e.id));

  const toggle = (id) => {
    onChange(selected.includes(id) ? selected.filter((x) => x !== id) : [...selected, id]);
  };

  return (
    <div style={{ position: 'relative' }} ref={ref}>
      <div
        onClick={() => setOpen((o) => !o)}
        style={{
          padding: '0.65rem 1rem',
          border: `1.5px solid ${open ? 'var(--color-primary)' : 'var(--color-border)'}`,
          borderRadius: 10, cursor: 'pointer', background: 'white',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          minHeight: 46, userSelect: 'none',
          boxShadow: open ? '0 0 0 3px rgba(108,127,216,0.12)' : 'none',
          transition: 'var(--transition)',
        }}
      >
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', flex: 1 }}>
          {selectedItems.length === 0 ? (
            <span style={{ color: '#aab0cc', fontSize: '0.9rem' }}>{placeholder}</span>
          ) : selectedItems.map((emp) => (
            <span key={emp.id} style={{
              background: 'var(--color-tab-bg)', color: 'var(--color-primary)',
              padding: '0.2rem 0.65rem', borderRadius: 20,
              fontSize: '0.78rem', fontWeight: 600,
            }}>{emp.name}</span>
          ))}
        </div>
        <span style={{ color: 'var(--color-text)', fontSize: '0.82rem', marginLeft: 8 }}>
          {open ? '▲' : '▼'}
        </span>
      </div>

      {open && (
        <div style={{
          position: 'absolute', top: '100%', left: 0, right: 0, zIndex: 300,
          background: 'white', border: '1.5px solid var(--color-border)',
          borderRadius: 12, boxShadow: 'var(--shadow-hover)', marginTop: 4,
          maxHeight: 230, overflowY: 'auto',
        }}>
          {employees.length === 0 ? (
            <div style={{ padding: '1rem', textAlign: 'center', color: 'var(--color-text)', fontSize: '0.85rem' }}>
              No employees found.
            </div>
          ) : employees.map((emp) => {
            const checked = selected.includes(emp.id);
            return (
              <label key={emp.id} onClick={() => toggle(emp.id)} style={{
                display: 'flex', alignItems: 'center', gap: '0.75rem',
                padding: '0.7rem 1rem', cursor: 'pointer',
                background: checked ? 'var(--color-card)' : 'transparent',
                borderBottom: '1px solid var(--color-border)', transition: 'background 0.15s',
              }}
              onMouseEnter={(e) => { if (!checked) e.currentTarget.style.background = 'var(--color-card)'; }}
              onMouseLeave={(e) => { if (!checked) e.currentTarget.style.background = checked ? 'var(--color-card)' : 'transparent'; }}
              >
                <div style={{
                  width: 18, height: 18, borderRadius: 5, flexShrink: 0,
                  border: `2px solid ${checked ? 'var(--color-primary)' : 'var(--color-border)'}`,
                  background: checked ? 'var(--color-primary)' : 'white',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                }}>
                  {checked && <span style={{ color: 'white', fontSize: '0.62rem', fontWeight: 700 }}>✓</span>}
                </div>
                <div style={{
                  width: 32, height: 32, borderRadius: '50%', flexShrink: 0,
                  overflow: 'hidden', background: 'var(--color-tab-bg)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1rem',
                }}>
                  {emp.photo_url
                    ? <img src={emp.photo_url} alt={emp.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                    : '👤'}
                </div>
                <div>
                  <div style={{ fontSize: '0.9rem', fontWeight: checked ? 700 : 500, color: 'var(--color-heading)' }}>
                    {emp.name}
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--color-text)' }}>
                    {emp.job_title} · <span style={{ color: 'var(--color-primary)' }}>{POSITION_LABELS[emp.position]}</span>
                  </div>
                </div>
              </label>
            );
          })}
        </div>
      )}
    </div>
  );
}

// Single-select employee dropdown (for team lead)
function SingleEmployeeDropdown({ employees, value, onChange, placeholder }) {
  const [open, setOpen] = useState(false);
  const ref = useRef();

  useEffect(() => {
    const h = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false); };
    document.addEventListener('mousedown', h);
    return () => document.removeEventListener('mousedown', h);
  }, []);

  const selected = employees.find((e) => e.id === value);

  return (
    <div style={{ position: 'relative' }} ref={ref}>
      <div
        onClick={() => setOpen((o) => !o)}
        style={{
          padding: '0.65rem 1rem',
          border: `1.5px solid ${open ? 'var(--color-primary)' : 'var(--color-border)'}`,
          borderRadius: 10, cursor: 'pointer', background: 'white',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          minHeight: 46, userSelect: 'none',
          boxShadow: open ? '0 0 0 3px rgba(108,127,216,0.12)' : 'none',
        }}
      >
        {selected ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <div style={{
              width: 28, height: 28, borderRadius: '50%', overflow: 'hidden',
              background: 'var(--color-tab-bg)', flexShrink: 0,
              display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.9rem',
            }}>
              {selected.photo_url
                ? <img src={selected.photo_url} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                : '👤'}
            </div>
            <span style={{ fontWeight: 600, color: 'var(--color-heading)', fontSize: '0.9rem' }}>
              {selected.name}
              <span style={{ fontWeight: 400, color: 'var(--color-text)', marginLeft: 6 }}>
                · {POSITION_LABELS[selected.position]}
              </span>
            </span>
          </div>
        ) : (
          <span style={{ color: '#aab0cc', fontSize: '0.9rem' }}>{placeholder}</span>
        )}
        <span style={{ color: 'var(--color-text)', fontSize: '0.82rem', marginLeft: 8 }}>
          {open ? '▲' : '▼'}
        </span>
      </div>

      {open && (
        <div style={{
          position: 'absolute', top: '100%', left: 0, right: 0, zIndex: 300,
          background: 'white', border: '1.5px solid var(--color-border)',
          borderRadius: 12, boxShadow: 'var(--shadow-hover)', marginTop: 4,
          maxHeight: 230, overflowY: 'auto',
        }}>
          {employees.length === 0 ? (
            <div style={{ padding: '1rem', textAlign: 'center', color: 'var(--color-text)', fontSize: '0.85rem' }}>
              No eligible employees found.<br />
              <span style={{ fontSize: '0.78rem' }}>Add employees with Team Lead / Manager / HOD position first.</span>
            </div>
          ) : employees.map((emp) => {
            const isSelected = emp.id === value;
            return (
              <div key={emp.id} onClick={() => { onChange(emp.id); setOpen(false); }} style={{
                display: 'flex', alignItems: 'center', gap: '0.75rem',
                padding: '0.7rem 1rem', cursor: 'pointer',
                background: isSelected ? 'var(--color-card)' : 'transparent',
                borderBottom: '1px solid var(--color-border)', transition: 'background 0.15s',
              }}
              onMouseEnter={(e) => { if (!isSelected) e.currentTarget.style.background = 'var(--color-card)'; }}
              onMouseLeave={(e) => { if (!isSelected) e.currentTarget.style.background = 'transparent'; }}
              >
                <div style={{
                  width: 34, height: 34, borderRadius: '50%', flexShrink: 0,
                  overflow: 'hidden', background: 'var(--color-tab-bg)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.1rem',
                }}>
                  {emp.photo_url
                    ? <img src={emp.photo_url} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                    : '👤'}
                </div>
                <div>
                  <div style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--color-heading)' }}>{emp.name}</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--color-text)' }}>
                    {emp.job_title} · <span style={{ color: 'var(--color-primary)' }}>{POSITION_LABELS[emp.position]}</span>
                  </div>
                </div>
                {isSelected && <span style={{ marginLeft: 'auto', color: 'var(--color-primary)', fontWeight: 700 }}>✓</span>}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export default function CreateTeamPage({ onNavigate }) {
  const [form, setForm] = useState({
    name: '',
    goal: '',
    team_lead_id: null,
    member_ids: [],
  });
  const [leadEmployees, setLeadEmployees]     = useState([]);
  const [memberEmployees, setMemberEmployees] = useState([]);
  const [files, setFiles]       = useState([]);         // File objects
  const [urls, setUrls]         = useState(['']);        // URL strings
  const [saving, setSaving]     = useState(false);
  const [toast, setToast]       = useState(null);
  const fileInputRef = useRef();

  const notify = (msg, type = 'success') => setToast({ message: msg, type });

  useEffect(() => {
    // Team leads: tl, manager, hod
    getEmployees({ position_in: 'tl,manager,hod' })
      .then((r) => setLeadEmployees(r.data.results ?? r.data))
      .catch(() => {});
    // Members: all employees (spec: all non-lead roles + TL/manager/HOD also visible)
    getEmployees()
      .then((r) => setMemberEmployees(r.data.results ?? r.data))
      .catch(() => {});
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((f) => ({ ...f, [name]: value }));
  };

  // File handling
  const handleFiles = (e) => {
    const newFiles = Array.from(e.target.files);
    setFiles((f) => [...f, ...newFiles]);
    e.target.value = '';
  };
  const removeFile = (idx) => setFiles((f) => f.filter((_, i) => i !== idx));

  // URL handling
  const updateUrl = (idx, val) => setUrls((u) => u.map((x, i) => i === idx ? val : x));
  const addUrl    = () => setUrls((u) => [...u, '']);
  const removeUrl = (idx) => setUrls((u) => u.filter((_, i) => i !== idx));

  const handleSubmit = async () => {
    if (!form.name.trim()) return notify('Team name is required.', 'error');
    if (!form.goal.trim()) return notify('Please describe the team goal.', 'error');

    setSaving(true);
    try {
      const fd = new FormData();
      fd.append('name', form.name);
      fd.append('goal', form.goal);
      if (form.team_lead_id) fd.append('team_lead_id', form.team_lead_id);
      form.member_ids.forEach((id) => fd.append('member_ids', id));
      files.forEach((f) => fd.append('resource_files', f));
      urls.filter((u) => u.trim()).forEach((u) => fd.append('resource_urls', u.trim()));

      await createTeam(fd);
      notify('Team launched successfully! 🚀');
      setTimeout(() => onNavigate('employees'), 1500);
    } catch {
      notify('Failed to create team. Please try again.', 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="page-container" style={{ maxWidth: 800 }}>
      {toast && <Toast message={toast.message} type={toast.type} onDone={() => setToast(null)} />}

      <div className="page-header">
        <div>
          <h1 className="page-title">Create AI Team</h1>
          <p className="page-subtitle">Assemble your AI team and define their mission</p>
        </div>
        <button className="btn btn-ghost" onClick={() => onNavigate('employees')}>← All Employees</button>
      </div>

      <div style={{
        background: 'white', border: '1.5px solid var(--color-border)',
        borderRadius: 20, padding: '2rem', boxShadow: 'var(--shadow-card)',
        display: 'flex', flexDirection: 'column', gap: '1.4rem',
      }}>

        {/* Team Name */}
        <div className="form-group" style={{ margin: 0 }}>
          <label className="form-label">Team Name *</label>
          <input
            className="form-input"
            name="name"
            value={form.name}
            onChange={handleChange}
            placeholder="e.g. Customer Success Squad"
          />
        </div>

        {/* Goal */}
        <div className="form-group" style={{ margin: 0 }}>
          <label className="form-label">Goal of the Team *</label>
          <textarea
            className="form-textarea"
            name="goal"
            value={form.goal}
            onChange={handleChange}
            placeholder="Describe the goal, purpose, and focus area of this team..."
            style={{ minHeight: 110 }}
          />
        </div>

        {/* Team Lead */}
        <div className="form-group" style={{ margin: 0 }}>
          <label className="form-label">
            Team Lead
            <span style={{ fontWeight: 400, color: 'var(--color-text)', marginLeft: 6, fontSize: '0.8rem' }}>
              (Team Lead / Manager / HOD only)
            </span>
          </label>
          <SingleEmployeeDropdown
            employees={leadEmployees}
            value={form.team_lead_id}
            onChange={(id) => setForm((f) => ({ ...f, team_lead_id: id }))}
            placeholder="Select a team lead..."
          />
        </div>

        {/* Team Members */}
        <div className="form-group" style={{ margin: 0 }}>
          <label className="form-label">
            Add Team Members
            <span style={{ fontWeight: 400, color: 'var(--color-text)', marginLeft: 6, fontSize: '0.8rem' }}>
              (select multiple — all positions visible)
            </span>
          </label>
          <EmployeeDropdown
            employees={memberEmployees}
            selected={form.member_ids}
            onChange={(ids) => setForm((f) => ({ ...f, member_ids: ids }))}
            placeholder="Select team members..."
          />
          {form.member_ids.length > 0 && (
            <div style={{ marginTop: '0.5rem', fontSize: '0.8rem', color: 'var(--color-text)' }}>
              {form.member_ids.length} member{form.member_ids.length !== 1 ? 's' : ''} selected
            </div>
          )}
        </div>

        {/* Resources */}
        <div style={{
          border: '1.5px solid var(--color-border)',
          borderRadius: 14, padding: '1.25rem',
          background: 'var(--color-card)',
        }}>
          <div style={{ fontWeight: 700, color: 'var(--color-heading)', marginBottom: '1rem', fontSize: '0.95rem' }}>
            📎 Add Resources
          </div>

          {/* File uploads */}
          <div style={{ marginBottom: '1.25rem' }}>
            <label className="form-label">Upload Documents</label>
            <input
              ref={fileInputRef}
              type="file"
              multiple
              style={{ display: 'none' }}
              onChange={handleFiles}
              accept=".pdf,.doc,.docx,.txt,.csv,.xls,.xlsx,.ppt,.pptx,.md"
            />
            <button
              className="btn btn-ghost"
              type="button"
              onClick={() => fileInputRef.current.click()}
              style={{ marginBottom: '0.6rem', width: '100%', justifyContent: 'center', borderStyle: 'dashed' }}
            >
              📂 Click to upload files (PDF, DOCX, XLSX, etc.)
            </button>
            {files.length > 0 && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                {files.map((f, idx) => (
                  <div key={idx} style={{
                    display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                    padding: '0.45rem 0.8rem', background: 'white',
                    border: '1px solid var(--color-border)', borderRadius: 8, fontSize: '0.85rem',
                  }}>
                    <span>📄 {f.name}</span>
                    <button
                      onClick={() => removeFile(idx)}
                      style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#C04035', fontSize: '1rem' }}
                    >✕</button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* URLs */}
          <div>
            <label className="form-label">Add URLs</label>
            {urls.map((url, idx) => (
              <div key={idx} style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.5rem' }}>
                <input
                  className="form-input"
                  type="url"
                  value={url}
                  onChange={(e) => updateUrl(idx, e.target.value)}
                  placeholder="https://example.com/resource"
                  style={{ flex: 1 }}
                />
                {urls.length > 1 && (
                  <button
                    onClick={() => removeUrl(idx)}
                    style={{
                      background: 'none', border: '1.5px solid var(--color-border)',
                      borderRadius: 8, padding: '0 0.75rem', cursor: 'pointer',
                      color: '#C04035', flexShrink: 0,
                    }}
                  >✕</button>
                )}
              </div>
            ))}
            <button className="btn btn-ghost btn-sm" onClick={addUrl} type="button">
              + Add another URL
            </button>
          </div>
        </div>

        {/* Submit */}
        <div style={{
          display: 'flex', justifyContent: 'flex-end', gap: '0.75rem',
          paddingTop: '1rem', borderTop: '1px solid var(--color-border)',
        }}>
          <button className="btn btn-ghost" onClick={() => onNavigate('employees')}>Cancel</button>
          <button
            className="btn btn-primary"
            onClick={handleSubmit}
            disabled={saving}
            style={{ padding: '0.6rem 2rem', fontSize: '1rem' }}
          >
            {saving ? 'Launching...' : '🚀 Launch Team'}
          </button>
        </div>
      </div>
    </div>
  );
}
