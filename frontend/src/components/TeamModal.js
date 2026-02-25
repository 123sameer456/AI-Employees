import React, { useState, useEffect, useRef } from 'react';
import { updateTeam, deleteTeam, deleteTeamResource } from '../api/teams';
import { getEmployees } from '../api/employees';

const POSITION_LABELS = {
  intern: 'Intern', jr: 'Junior', sr: 'Senior',
  tl: 'Team Lead', manager: 'Manager', hod: 'Head of Dept',
};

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
      <div onClick={() => setOpen((o) => !o)} style={{
        padding: '0.6rem 1rem', border: `1.5px solid ${open ? 'var(--color-primary)' : 'var(--color-border)'}`,
        borderRadius: 10, cursor: 'pointer', background: 'white',
        display: 'flex', alignItems: 'center', justifyContent: 'space-between', minHeight: 44, userSelect: 'none',
      }}>
        {selected ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem' }}>
            <div style={{ width: 26, height: 26, borderRadius: '50%', overflow: 'hidden', background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem' }}>
              {selected.photo_url ? <img src={selected.photo_url} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> : '👤'}
            </div>
            <span style={{ fontWeight: 600, color: 'var(--color-heading)', fontSize: '0.88rem' }}>{selected.name} · <span style={{ color: 'var(--color-text)', fontWeight: 400 }}>{POSITION_LABELS[selected.position]}</span></span>
          </div>
        ) : (
          <span style={{ color: '#aab0cc', fontSize: '0.88rem' }}>{placeholder}</span>
        )}
        <span style={{ color: 'var(--color-text)', fontSize: '0.8rem', marginLeft: 6 }}>{open ? '▲' : '▼'}</span>
      </div>
      {open && (
        <div style={{ position: 'absolute', top: '100%', left: 0, right: 0, zIndex: 400, background: 'white', border: '1.5px solid var(--color-border)', borderRadius: 12, boxShadow: 'var(--shadow-hover)', marginTop: 4, maxHeight: 200, overflowY: 'auto' }}>
          {employees.map((emp) => (
            <div key={emp.id} onClick={() => { onChange(emp.id); setOpen(false); }} style={{ display: 'flex', alignItems: 'center', gap: '0.7rem', padding: '0.65rem 1rem', cursor: 'pointer', background: emp.id === value ? 'var(--color-card)' : 'transparent', borderBottom: '1px solid var(--color-border)' }}>
              <div style={{ width: 30, height: 30, borderRadius: '50%', overflow: 'hidden', background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1rem' }}>
                {emp.photo_url ? <img src={emp.photo_url} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> : '👤'}
              </div>
              <div>
                <div style={{ fontSize: '0.88rem', fontWeight: 600, color: 'var(--color-heading)' }}>{emp.name}</div>
                <div style={{ fontSize: '0.74rem', color: 'var(--color-text)' }}>{POSITION_LABELS[emp.position]}</div>
              </div>
              {emp.id === value && <span style={{ marginLeft: 'auto', color: 'var(--color-primary)' }}>✓</span>}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function MultiEmployeeDropdown({ employees, selected, onChange, placeholder }) {
  const [open, setOpen] = useState(false);
  const ref = useRef();
  useEffect(() => {
    const h = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false); };
    document.addEventListener('mousedown', h);
    return () => document.removeEventListener('mousedown', h);
  }, []);
  const toggle = (id) => onChange(selected.includes(id) ? selected.filter((x) => x !== id) : [...selected, id]);
  const selectedItems = employees.filter((e) => selected.includes(e.id));
  return (
    <div style={{ position: 'relative' }} ref={ref}>
      <div onClick={() => setOpen((o) => !o)} style={{ padding: '0.6rem 1rem', border: `1.5px solid ${open ? 'var(--color-primary)' : 'var(--color-border)'}`, borderRadius: 10, cursor: 'pointer', background: 'white', display: 'flex', alignItems: 'center', justifyContent: 'space-between', minHeight: 44, userSelect: 'none' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.3rem', flex: 1 }}>
          {selectedItems.length === 0
            ? <span style={{ color: '#aab0cc', fontSize: '0.88rem' }}>{placeholder}</span>
            : selectedItems.map((e) => <span key={e.id} style={{ background: 'var(--color-tab-bg)', color: 'var(--color-primary)', padding: '0.18rem 0.55rem', borderRadius: 20, fontSize: '0.75rem', fontWeight: 600 }}>{e.name}</span>)
          }
        </div>
        <span style={{ color: 'var(--color-text)', fontSize: '0.8rem', marginLeft: 6 }}>{open ? '▲' : '▼'}</span>
      </div>
      {open && (
        <div style={{ position: 'absolute', top: '100%', left: 0, right: 0, zIndex: 400, background: 'white', border: '1.5px solid var(--color-border)', borderRadius: 12, boxShadow: 'var(--shadow-hover)', marginTop: 4, maxHeight: 200, overflowY: 'auto' }}>
          {employees.map((emp) => {
            const checked = selected.includes(emp.id);
            return (
              <label key={emp.id} onClick={() => toggle(emp.id)} style={{ display: 'flex', alignItems: 'center', gap: '0.7rem', padding: '0.65rem 1rem', cursor: 'pointer', background: checked ? 'var(--color-card)' : 'transparent', borderBottom: '1px solid var(--color-border)' }}>
                <div style={{ width: 17, height: 17, borderRadius: 4, border: `2px solid ${checked ? 'var(--color-primary)' : 'var(--color-border)'}`, background: checked ? 'var(--color-primary)' : 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                  {checked && <span style={{ color: 'white', fontSize: '0.6rem', fontWeight: 700 }}>✓</span>}
                </div>
                <div style={{ width: 28, height: 28, borderRadius: '50%', overflow: 'hidden', background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.9rem' }}>
                  {emp.photo_url ? <img src={emp.photo_url} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> : '👤'}
                </div>
                <div>
                  <div style={{ fontSize: '0.88rem', fontWeight: checked ? 700 : 500, color: 'var(--color-heading)' }}>{emp.name}</div>
                  <div style={{ fontSize: '0.74rem', color: 'var(--color-text)' }}>{POSITION_LABELS[emp.position]}</div>
                </div>
              </label>
            );
          })}
        </div>
      )}
    </div>
  );
}

export default function TeamModal({ team, onClose, onRefresh, onNotify }) {
  const [form, setForm]               = useState({});
  const [leadEmployees, setLeadEmployees]     = useState([]);
  const [allEmployees, setAllEmployees]       = useState([]);
  const [newFiles, setNewFiles]       = useState([]);
  const [newUrls, setNewUrls]         = useState(['']);
  const [saving, setSaving]           = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const fileRef = useRef();

  useEffect(() => {
    if (!team) return;
    setForm({
      name: team.name,
      goal: team.goal,
      status: team.status,
      team_lead_id: team.team_lead_detail?.id || null,
      member_ids: (team.members_detail || []).map((m) => m.id),
    });
    setNewFiles([]);
    setNewUrls(['']);
    setConfirmDelete(false);
  }, [team]);

  useEffect(() => {
    getEmployees({ position_in: 'tl,manager,hod' }).then((r) => setLeadEmployees(r.data.results ?? r.data)).catch(() => {});
    getEmployees().then((r) => setAllEmployees(r.data.results ?? r.data)).catch(() => {});
  }, []);

  const handleChange = (e) => setForm((f) => ({ ...f, [e.target.name]: e.target.value }));

  const handleFiles = (e) => { setNewFiles((f) => [...f, ...Array.from(e.target.files)]); e.target.value = ''; };
  const removeNewFile = (idx) => setNewFiles((f) => f.filter((_, i) => i !== idx));
  const updateUrl = (idx, val) => setNewUrls((u) => u.map((x, i) => i === idx ? val : x));
  const addUrl    = () => setNewUrls((u) => [...u, '']);
  const removeUrl = (idx) => setNewUrls((u) => u.filter((_, i) => i !== idx));

  const handleDeleteResource = async (resourceId) => {
    try {
      await deleteTeamResource(team.id, resourceId);
      onNotify('Resource removed.');
      onRefresh();
    } catch { onNotify('Failed to remove resource.', 'error'); }
  };

  const handleSave = async () => {
    if (!form.name?.trim()) return onNotify('Team name is required.', 'error');
    setSaving(true);
    try {
      const fd = new FormData();
      fd.append('name', form.name);
      fd.append('goal', form.goal);
      fd.append('status', form.status);
      if (form.team_lead_id) fd.append('team_lead_id', form.team_lead_id);
      (form.member_ids || []).forEach((id) => fd.append('member_ids', id));
      newFiles.forEach((f) => fd.append('resource_files', f));
      newUrls.filter((u) => u.trim()).forEach((u) => fd.append('resource_urls', u.trim()));
      await updateTeam(team.id, fd);
      onNotify('Team updated successfully.');
      onRefresh();
      onClose();
    } catch { onNotify('Failed to update team.', 'error'); }
    finally { setSaving(false); }
  };

  const handleDelete = async () => {
    if (!confirmDelete) { setConfirmDelete(true); return; }
    setSaving(true);
    try {
      await deleteTeam(team.id);
      onNotify('Team deleted.');
      onRefresh();
      onClose();
    } catch { onNotify('Failed to delete team.', 'error'); }
    finally { setSaving(false); }
  };

  if (!team) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-box" style={{ maxWidth: 620, maxHeight: '90vh', overflowY: 'auto' }} onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <span style={{ fontSize: '1.6rem' }}>👥</span>
            <div>
              <div className="modal-title" style={{ marginBottom: 0 }}>{team.name}</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--color-text)' }}>
                {team.member_count} member{team.member_count !== 1 ? 's' : ''} · AI Team
              </div>
            </div>
          </div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>

        {/* Name */}
        <div className="form-group">
          <label className="form-label">Team Name *</label>
          <input className="form-input" name="name" value={form.name || ''} onChange={handleChange} />
        </div>

        {/* Goal */}
        <div className="form-group">
          <label className="form-label">Goal of the Team</label>
          <textarea className="form-textarea" name="goal" value={form.goal || ''} onChange={handleChange} style={{ minHeight: 90 }} />
        </div>

        {/* Status + Lead in one row */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '1rem' }}>
          <div className="form-group">
            <label className="form-label">Status</label>
            <select className="form-select" name="status" value={form.status || 'hired'} onChange={handleChange}>
              <option value="hired">✅ Hired</option>
              <option value="fired">🔴 Fired</option>
            </select>
          </div>
          <div className="form-group">
            <label className="form-label">Team Lead</label>
            <SingleEmployeeDropdown
              employees={leadEmployees}
              value={form.team_lead_id}
              onChange={(id) => setForm((f) => ({ ...f, team_lead_id: id }))}
              placeholder="Select team lead..."
            />
          </div>
        </div>

        {/* Members */}
        <div className="form-group">
          <label className="form-label">Team Members</label>
          <MultiEmployeeDropdown
            employees={allEmployees}
            selected={form.member_ids || []}
            onChange={(ids) => setForm((f) => ({ ...f, member_ids: ids }))}
            placeholder="Select members..."
          />
        </div>

        {/* Existing resources */}
        {team.resources?.length > 0 && (
          <div className="form-group">
            <label className="form-label">Existing Resources</label>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
              {team.resources.map((r) => (
                <div key={r.id} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0.45rem 0.8rem', background: 'var(--color-card)', border: '1px solid var(--color-border)', borderRadius: 8, fontSize: '0.85rem' }}>
                  <span>{r.resource_type === 'file' ? '📄' : '🔗'} {r.name}</span>
                  <button onClick={() => handleDeleteResource(r.id)} style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#C04035' }}>✕</button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Add new resources */}
        <div style={{ border: '1.5px solid var(--color-border)', borderRadius: 12, padding: '1rem', background: 'var(--color-card)' }}>
          <div style={{ fontWeight: 600, color: 'var(--color-heading)', marginBottom: '0.75rem', fontSize: '0.88rem' }}>📎 Add New Resources</div>
          <input ref={fileRef} type="file" multiple style={{ display: 'none' }} onChange={handleFiles} />
          <button className="btn btn-ghost btn-sm" onClick={() => fileRef.current.click()} style={{ marginBottom: '0.6rem', borderStyle: 'dashed' }}>
            📂 Upload files
          </button>
          {newFiles.map((f, idx) => (
            <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.35rem 0.7rem', background: 'white', border: '1px solid var(--color-border)', borderRadius: 7, fontSize: '0.82rem', marginBottom: '0.3rem' }}>
              <span>📄 {f.name}</span>
              <button onClick={() => removeNewFile(idx)} style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#C04035' }}>✕</button>
            </div>
          ))}
          <div style={{ marginTop: '0.5rem' }}>
            {newUrls.map((url, idx) => (
              <div key={idx} style={{ display: 'flex', gap: '0.4rem', marginBottom: '0.4rem' }}>
                <input className="form-input" type="url" value={url} onChange={(e) => updateUrl(idx, e.target.value)} placeholder="https://example.com" style={{ flex: 1, padding: '0.5rem 0.8rem', fontSize: '0.85rem' }} />
                {newUrls.length > 1 && <button onClick={() => removeUrl(idx)} style={{ background: 'none', border: '1.5px solid var(--color-border)', borderRadius: 7, padding: '0 0.65rem', cursor: 'pointer', color: '#C04035' }}>✕</button>}
              </div>
            ))}
            <button className="btn btn-ghost btn-sm" onClick={addUrl}>+ Add URL</button>
          </div>
        </div>

        {/* Actions */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '1.5rem', paddingTop: '1.25rem', borderTop: '1px solid var(--color-border)' }}>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <button className="btn btn-danger btn-sm" onClick={handleDelete} disabled={saving}>
              {confirmDelete ? '⚠️ Confirm Delete' : '🗑 Delete'}
            </button>
            {confirmDelete && <button className="btn btn-ghost btn-sm" onClick={() => setConfirmDelete(false)}>Cancel</button>}
          </div>
          <div style={{ display: 'flex', gap: '0.75rem' }}>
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
