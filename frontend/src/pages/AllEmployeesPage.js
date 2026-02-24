import React, { useState, useEffect, useCallback } from 'react';
import { getEmployees } from '../api/employees';
import EmployeeModal from '../components/EmployeeModal';

const POSITION_LABELS = {
  intern: 'Intern', jr: 'Junior', sr: 'Senior',
  tl: 'Team Lead', manager: 'Manager', hod: 'Head of Dept',
};

const MODEL_LABELS = {
  'openai-4o-mini':    { label: 'GPT-4o Mini',    icon: '🟢' },
  'gemini-2.5-pro':    { label: 'Gemini 2.5 Pro', icon: '🔵' },
  'claude-sonnet-4.6': { label: 'Claude Sonnet',  icon: '🟠' },
};

function Toast({ message, type, onDone }) {
  useEffect(() => {
    const t = setTimeout(onDone, 2800);
    return () => clearTimeout(t);
  }, [onDone]);
  return <div className={`toast ${type}`}>{message}</div>;
}

export default function AllEmployeesPage({ onNavigate }) {
  const [employees, setEmployees]   = useState([]);
  const [loading, setLoading]       = useState(true);
  const [search, setSearch]         = useState('');
  const [selected, setSelected]     = useState(null);
  const [toast, setToast]           = useState(null);

  const notify = (message, type = 'success') => setToast({ message, type });

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const res = await getEmployees({ ...(search ? { search } : {}) });
      setEmployees(res.data.results ?? res.data);
    } catch {
      notify('Failed to load employees.', 'error');
    } finally {
      setLoading(false);
    }
  }, [search]);

  useEffect(() => { fetchData(); }, [fetchData]);

  return (
    <div className="page-container">
      {toast && <Toast message={toast.message} type={toast.type} onDone={() => setToast(null)} />}

      <div className="page-header">
        <div>
          <h1 className="page-title">All Employees</h1>
          <p className="page-subtitle">
            {employees.length} AI employee{employees.length !== 1 ? 's' : ''} · click any row to edit
          </p>
        </div>
        <button className="btn btn-primary" onClick={() => onNavigate('create-employee')}>
          + Hire New Employee
        </button>
      </div>

      {/* Search */}
      <div style={{ marginBottom: '1.5rem' }}>
        <div className="search-wrapper">
          <span className="search-icon">🔍</span>
          <input
            className="search-input"
            placeholder="Search by name or job title..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      <div className="admin-table-wrapper">
        {loading ? (
          <div className="loading-state">
            <div className="spinner" />
            <div>Loading employees...</div>
          </div>
        ) : (
          <table className="int-table">
            <thead>
              <tr>
                <th>Employee</th>
                <th>Position</th>
                <th>AI Model</th>
                <th>Integrations</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {employees.length === 0 ? (
                <tr>
                  <td colSpan="5" style={{ textAlign: 'center', padding: '3rem', color: 'var(--color-text)' }}>
                    <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>👥</div>
                    No employees yet.{' '}
                    <span
                      style={{ color: 'var(--color-primary)', cursor: 'pointer', fontWeight: 600 }}
                      onClick={() => onNavigate('create-employee')}
                    >
                      Hire your first AI employee →
                    </span>
                  </td>
                </tr>
              ) : (
                employees.map((emp) => {
                  const isFired = emp.employment_status === 'fired';
                  const model   = MODEL_LABELS[emp.ai_model] || { label: emp.ai_model, icon: '🤖' };

                  return (
                    <tr
                      key={emp.id}
                      onClick={() => setSelected(emp)}
                      style={{ cursor: 'pointer', opacity: isFired ? 0.75 : 1 }}
                    >
                      {/* Employee name + avatar */}
                      <td>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                          <div style={{
                            width: 40, height: 40, borderRadius: '50%',
                            overflow: 'hidden', flexShrink: 0,
                            background: 'var(--color-tab-bg)',
                            display: 'flex', alignItems: 'center', justifyContent: 'center',
                            fontSize: '1.2rem',
                          }}>
                            {emp.photo_url
                              ? <img src={emp.photo_url} alt={emp.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                              : '👤'}
                          </div>
                          <div>
                            <div style={{
                              fontWeight: 700,
                              color: isFired ? 'var(--color-text)' : 'var(--color-heading)',
                              textDecoration: isFired ? 'line-through' : 'none',
                            }}>
                              {emp.name}
                            </div>
                            <div style={{ fontSize: '0.8rem', color: 'var(--color-text)' }}>
                              {emp.job_title}
                            </div>
                          </div>
                        </div>
                      </td>

                      {/* Position */}
                      <td>
                        <span style={{
                          background: 'var(--color-tab-bg)',
                          color: 'var(--color-heading)',
                          padding: '0.22rem 0.65rem',
                          borderRadius: 20,
                          fontSize: '0.78rem',
                          fontWeight: 600,
                        }}>
                          {POSITION_LABELS[emp.position] || emp.position}
                        </span>
                      </td>

                      {/* AI Model */}
                      <td>
                        <span style={{ fontSize: '0.88rem', color: 'var(--color-text)' }}>
                          {model.icon} {model.label}
                        </span>
                      </td>

                      {/* Integration count */}
                      <td>
                        <span style={{
                          background: emp.integration_count > 0 ? 'rgba(108,127,216,0.12)' : 'var(--color-card)',
                          color: emp.integration_count > 0 ? 'var(--color-primary)' : 'var(--color-text)',
                          padding: '0.22rem 0.65rem',
                          borderRadius: 20,
                          fontSize: '0.78rem',
                          fontWeight: 600,
                        }}>
                          {emp.integration_count} integration{emp.integration_count !== 1 ? 's' : ''}
                        </span>
                      </td>

                      {/* Employment Status */}
                      <td>
                        <span style={{
                          padding: '0.28rem 0.8rem',
                          borderRadius: 20,
                          fontSize: '0.75rem',
                          fontWeight: 700,
                          textTransform: 'uppercase',
                          letterSpacing: '0.5px',
                          ...(isFired
                            ? { background: 'rgba(242,122,107,0.15)', color: '#C04035' }
                            : { background: 'rgba(94,207,177,0.15)', color: '#1F8C70' }
                          ),
                        }}>
                          {isFired ? '🔴 Fired' : '✅ Hired'}
                        </span>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        )}
      </div>

      {selected && (
        <EmployeeModal
          employee={selected}
          onClose={() => setSelected(null)}
          onRefresh={fetchData}
          onNotify={notify}
        />
      )}
    </div>
  );
}
