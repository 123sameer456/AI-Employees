import React, { useState, useEffect, useCallback } from 'react';
import {
  getIntegrations,
  createIntegration,
  updateIntegration,
  deleteIntegration,
} from '../api/integrations';
import SearchBar from './SearchBar';
import AdminModal from './AdminModal';

function Toast({ message, type, onDone }) {
  useEffect(() => {
    const t = setTimeout(onDone, 2800);
    return () => clearTimeout(t);
  }, [onDone]);
  return <div className={`toast ${type}`}>{message}</div>;
}

export default function AdminTable() {
  const [items, setItems] = useState([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [modal, setModal] = useState(null);     // null | 'add' | <item obj>
  const [saving, setSaving] = useState(false);
  const [toast, setToast] = useState(null);

  const notify = (message, type = 'success') => setToast({ message, type });

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const res = await getIntegrations({
        ...(search ? { search } : {}),
        ...(statusFilter ? { status: statusFilter } : {}),
      });
      setItems(res.data.results ?? res.data);
    } catch {
      notify('Failed to load integrations.', 'error');
    } finally {
      setLoading(false);
    }
  }, [search, statusFilter]);

  useEffect(() => { fetchData(); }, [fetchData]);

  const handleSave = async (formData) => {
    setSaving(true);
    try {
      if (modal && modal !== 'add') {
        await updateIntegration(modal.id, formData);
        notify('Integration updated successfully.');
      } else {
        await createIntegration(formData);
        notify('Integration created successfully.');
      }
      setModal(null);
      fetchData();
    } catch (err) {
      const msg = err.response?.status === 403
        ? 'Permission denied. Are you logged in as admin?'
        : 'Failed to save. Please try again.';
      notify(msg, 'error');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (item) => {
    if (!window.confirm(`Delete "${item.heading}"? This cannot be undone.`)) return;
    try {
      await deleteIntegration(item.id);
      notify('Integration deleted.');
      fetchData();
    } catch (err) {
      const msg = err.response?.status === 403
        ? 'Permission denied.'
        : 'Delete failed.';
      notify(msg, 'error');
    }
  };

  return (
    <div className="page-container">
      {toast && (
        <Toast
          message={toast.message}
          type={toast.type}
          onDone={() => setToast(null)}
        />
      )}

      <div className="page-header">
        <div>
          <h1 className="page-title">Admin Panel</h1>
          <p className="page-subtitle">Manage all integrations — create, edit, delete, and filter.</p>
        </div>
        <button className="btn btn-primary" onClick={() => setModal('add')}>
          + Add Integration
        </button>
      </div>

      <div className="admin-table-wrapper">
        <div className="admin-controls">
          <SearchBar
            value={search}
            onChange={setSearch}
            placeholder="Search by name or description..."
          />
          <div className="admin-controls-right">
            <select
              className="filter-select"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="">All Statuses</option>
              <option value="active">Active</option>
              <option value="deactive">Deactive</option>
              <option value="enable">Enable</option>
            </select>
          </div>
        </div>

        {loading ? (
          <div className="loading-state">
            <div className="spinner" />
            <div>Loading integrations...</div>
          </div>
        ) : (
          <table className="int-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Logo</th>
                <th>Heading</th>
                <th>Description</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.length === 0 ? (
                <tr className="table-empty">
                  <td colSpan="6">No integrations found.</td>
                </tr>
              ) : (
                items.map((item) => (
                  <tr key={item.id}>
                    <td style={{ color: '#aab0cc', fontSize: '0.8rem' }}>#{item.id}</td>
                    <td>
                      {item.logo_url ? (
                        <img src={item.logo_url} alt={item.heading} className="table-logo" />
                      ) : (
                        <div className="table-logo-placeholder">🔌</div>
                      )}
                    </td>
                    <td><span className="table-heading">{item.heading}</span></td>
                    <td><span className="table-para">{item.paragraph}</span></td>
                    <td><span className={`status-badge ${item.status}`}>{item.status}</span></td>
                    <td>
                      <div className="action-btns">
                        <button
                          className="btn btn-primary btn-sm"
                          onClick={() => setModal(item)}
                        >
                          Edit
                        </button>
                        <button
                          className="btn btn-danger btn-sm"
                          onClick={() => handleDelete(item)}
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        )}
      </div>

      {modal && (
        <AdminModal
          item={modal === 'add' ? null : modal}
          onClose={() => setModal(null)}
          onSave={handleSave}
          saving={saving}
        />
      )}
    </div>
  );
}
