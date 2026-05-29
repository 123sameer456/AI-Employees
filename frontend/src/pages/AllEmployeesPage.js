import React, { useState, useEffect, useCallback, useRef } from 'react';
import { getEmployees } from '../api/employees';
import { getTeams } from '../api/teams';
import EmployeeModal from '../components/EmployeeModal';
import TeamModal from '../components/TeamModal';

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
  useEffect(() => { const t = setTimeout(onDone, 2800); return () => clearTimeout(t); }, [onDone]);
  return <div className={`toast ${type}`}>{message}</div>;
}

function StatusBadge({ status }) {
  const isFired = status === 'fired';
  return (
    <span style={{
      padding: '0.28rem 0.8rem', borderRadius: 20, fontSize: '0.75rem',
      fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.5px',
      ...(isFired
        ? { background: 'rgba(242,122,107,0.15)', color: '#C04035' }
        : { background: 'rgba(94,207,177,0.15)', color: '#1F8C70' }),
    }}>
      {isFired ? '🔴 Fired' : '✅ Hired'}
    </span>
  );
}

function TypeLabel({ type }) {
  const isTeam = type === 'team';
  return (
    <span style={{
      padding: '0.18rem 0.6rem', borderRadius: 20, fontSize: '0.7rem',
      fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.4px',
      ...(isTeam
        ? { background: 'rgba(123,184,245,0.18)', color: '#1F6FB5' }
        : { background: 'rgba(108,127,216,0.13)', color: 'var(--color-primary)' }),
    }}>
      {isTeam ? '👥 Team' : '🤖 Employee'}
    </span>
  );
}

// Employee row
function EmployeeRow({ emp, onClick }) {
  const isFired = emp.employment_status === 'fired';
  const model = MODEL_LABELS[emp.ai_model] || { label: emp.ai_model, icon: '🤖' };
  return (
    <tr onClick={onClick} style={{ cursor: 'pointer', opacity: isFired ? 0.75 : 1 }}>
      <td>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{ width: 40, height: 40, borderRadius: '50%', overflow: 'hidden', flexShrink: 0, background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.2rem' }}>
            {emp.photo_url ? <img src={emp.photo_url} alt={emp.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> : '👤'}
          </div>
          <div>
            <div style={{ fontWeight: 700, color: isFired ? 'var(--color-text)' : 'var(--color-heading)', textDecoration: isFired ? 'line-through' : 'none' }}>
              {emp.name}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--color-text)' }}>{emp.job_title}</div>
          </div>
        </div>
      </td>
      <td><TypeLabel type="employee" /></td>
      <td>
        <span style={{ background: 'var(--color-tab-bg)', color: 'var(--color-heading)', padding: '0.22rem 0.65rem', borderRadius: 20, fontSize: '0.78rem', fontWeight: 600 }}>
          {POSITION_LABELS[emp.position] || emp.position}
        </span>
      </td>
      <td><span style={{ fontSize: '0.88rem', color: 'var(--color-text)' }}>{model.icon} {model.label}</span></td>
      <td>
        <span style={{ background: emp.integration_count > 0 ? 'rgba(108,127,216,0.12)' : 'var(--color-card)', color: emp.integration_count > 0 ? 'var(--color-primary)' : 'var(--color-text)', padding: '0.22rem 0.65rem', borderRadius: 20, fontSize: '0.78rem', fontWeight: 600 }}>
          {emp.integration_count} integration{emp.integration_count !== 1 ? 's' : ''}
        </span>
      </td>
      <td><StatusBadge status={emp.employment_status} /></td>
    </tr>
  );
}

// Team row
function TeamRow({ team, onClick }) {
  const isFired = team.status === 'fired';
  return (
    <tr onClick={onClick} style={{ cursor: 'pointer', opacity: isFired ? 0.75 : 1 }}>
      <td>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.3rem', flexShrink: 0 }}>
            👥
          </div>
          <div>
            <div style={{ fontWeight: 700, color: isFired ? 'var(--color-text)' : 'var(--color-heading)', textDecoration: isFired ? 'line-through' : 'none' }}>
              {team.name}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--color-text)', maxWidth: 220, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
              {team.goal}
            </div>
          </div>
        </div>
      </td>
      <td><TypeLabel type="team" /></td>
      {/* Team lead */}
      <td>
        {team.team_lead_detail ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <div style={{ width: 26, height: 26, borderRadius: '50%', overflow: 'hidden', background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem' }}>
              {team.team_lead_detail.photo_url
                ? <img src={team.team_lead_detail.photo_url} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                : '👤'}
            </div>
            <span style={{ fontSize: '0.85rem', color: 'var(--color-heading)', fontWeight: 600 }}>{team.team_lead_detail.name}</span>
          </div>
        ) : (
          <span style={{ color: '#aab0cc', fontSize: '0.82rem' }}>No lead</span>
        )}
      </td>
      {/* Member count */}
      <td>
        <span style={{ background: team.member_count > 0 ? 'rgba(108,127,216,0.12)' : 'var(--color-card)', color: team.member_count > 0 ? 'var(--color-primary)' : 'var(--color-text)', padding: '0.22rem 0.65rem', borderRadius: 20, fontSize: '0.78rem', fontWeight: 600 }}>
          {team.member_count} member{team.member_count !== 1 ? 's' : ''}
        </span>
      </td>
      <td><StatusBadge status={team.status} /></td>
    </tr>
  );
}

export default function AllEmployeesPage({ onNavigate }) {
  const [tab, setTab]               = useState('all');
  const [employees, setEmployees]   = useState([]);
  const [createOpen, setCreateOpen] = useState(false);
  const dropRef = useRef();

  useEffect(() => {
    const handler = (e) => {
      if (dropRef.current && !dropRef.current.contains(e.target)) setCreateOpen(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);
  const [teams, setTeams]           = useState([]);
  const [loading, setLoading]       = useState(true);
  const [search, setSearch]         = useState('');
  const [selectedEmployee, setSelectedEmployee] = useState(null);
  const [selectedTeam, setSelectedTeam]         = useState(null);
  const [toast, setToast]           = useState(null);

  const notify = (message, type = 'success') => setToast({ message, type });

  const fetchAll = useCallback(async () => {
    setLoading(true);
    try {
      const params = search ? { search } : {};
      const [empRes, teamRes] = await Promise.all([
        getEmployees(params),
        getTeams(params),
      ]);
      setEmployees(empRes.data.results ?? empRes.data);
      setTeams(teamRes.data.results ?? teamRes.data);
    } catch {
      notify('Failed to load data.', 'error');
    } finally {
      setLoading(false);
    }
  }, [search]);

  useEffect(() => { fetchAll(); }, [fetchAll]);

  const totalCount = employees.length + teams.length;

  const renderRows = () => {
    if (tab === 'employees') {
      if (employees.length === 0) return <tr><td colSpan="6" style={{ textAlign: 'center', padding: '3rem', color: 'var(--color-text)' }}>No employees found.</td></tr>;
      return employees.map((emp) => <EmployeeRow key={`emp-${emp.id}`} emp={emp} onClick={() => setSelectedEmployee(emp)} />);
    }
    if (tab === 'teams') {
      if (teams.length === 0) return <tr><td colSpan="6" style={{ textAlign: 'center', padding: '3rem', color: 'var(--color-text)' }}>No teams found.</td></tr>;
      return teams.map((team) => <TeamRow key={`team-${team.id}`} team={team} onClick={() => setSelectedTeam(team)} />);
    }
    // All tab — interleave employees + teams sorted by created_at
    const combined = [
      ...employees.map((e) => ({ ...e, _type: 'employee' })),
      ...teams.map((t) => ({ ...t, _type: 'team' })),
    ].sort((a, b) => new Date(b.created_at) - new Date(a.created_at));

    if (combined.length === 0) return (
      <tr><td colSpan="6" style={{ textAlign: 'center', padding: '3rem', color: 'var(--color-text)' }}>
        <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>👥</div>
        Nothing here yet.{' '}
        <span style={{ color: 'var(--color-primary)', cursor: 'pointer', fontWeight: 600 }} onClick={() => onNavigate('create-employee')}>
          Create your first AI employee →
        </span>
      </td></tr>
    );

    return combined.map((item) =>
      item._type === 'employee'
        ? <EmployeeRow key={`emp-${item.id}`} emp={item} onClick={() => setSelectedEmployee(item)} />
        : <TeamRow key={`team-${item.id}`} team={item} onClick={() => setSelectedTeam(item)} />
    );
  };

  return (
    <div className="page-container">
      {toast && <Toast message={toast.message} type={toast.type} onDone={() => setToast(null)} />}

      <div className="page-header">
        <div>
          <h1 className="page-title">All Employees</h1>
          <p className="page-subtitle">
            {employees.length} AI employee{employees.length !== 1 ? 's' : ''} · {teams.length} team{teams.length !== 1 ? 's' : ''} · click any row to edit
          </p>
        </div>
        <div style={{ position: 'relative' }} ref={dropRef}>
          <button className="btn btn-primary" onClick={() => setCreateOpen((o) => !o)} style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            + Create
            <span style={{ fontSize: '0.7rem', transform: createOpen ? 'rotate(180deg)' : 'rotate(0deg)', transition: 'transform 0.18s', display: 'inline-block' }}>▼</span>
          </button>

          {createOpen && (
            <div style={{ position: 'absolute', top: 'calc(100% + 8px)', right: 0, background: 'white', border: '1.5px solid var(--color-border)', borderRadius: 12, boxShadow: 'var(--shadow-hover)', minWidth: 210, zIndex: 500, overflow: 'hidden' }}>
              <button
                onClick={() => { onNavigate('create-employee'); setCreateOpen(false); }}
                style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', width: '100%', padding: '0.85rem 1.1rem', background: 'none', border: 'none', cursor: 'pointer', fontFamily: 'var(--font)', fontSize: '0.9rem', fontWeight: 600, color: 'var(--color-heading)', textAlign: 'left', borderBottom: '1px solid var(--color-border)', transition: 'background 0.15s' }}
                onMouseEnter={(e) => e.currentTarget.style.background = 'var(--color-card)'}
                onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
              >
                <span style={{ width: 32, height: 32, borderRadius: 8, background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1rem', flexShrink: 0 }}>🤖</span>
                <div>
                  <div>Create AI Employee</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--color-text)', fontWeight: 400 }}>Hire an AI team member</div>
                </div>
              </button>
              <button
                onClick={() => { onNavigate('create-team'); setCreateOpen(false); }}
                style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', width: '100%', padding: '0.85rem 1.1rem', background: 'none', border: 'none', cursor: 'pointer', fontFamily: 'var(--font)', fontSize: '0.9rem', fontWeight: 600, color: 'var(--color-heading)', textAlign: 'left', transition: 'background 0.15s' }}
                onMouseEnter={(e) => e.currentTarget.style.background = 'var(--color-card)'}
                onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
              >
                <span style={{ width: 32, height: 32, borderRadius: 8, background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1rem', flexShrink: 0 }}>👥</span>
                <div>
                  <div>Create AI Team</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--color-text)', fontWeight: 400 }}>Assemble a team</div>
                </div>
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Tabs + Search */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div className="tabs-container" style={{ marginBottom: 0 }}>
          <button className={`tab-btn ${tab === 'all' ? 'active' : ''}`} onClick={() => setTab('all')}>
            All <span style={{ opacity: 0.6, fontWeight: 400, fontSize: '0.82rem', marginLeft: 4 }}>({totalCount})</span>
          </button>
          <button className={`tab-btn ${tab === 'employees' ? 'active' : ''}`} onClick={() => setTab('employees')}>
            AI Employees <span style={{ opacity: 0.6, fontWeight: 400, fontSize: '0.82rem', marginLeft: 4 }}>({employees.length})</span>
          </button>
          <button className={`tab-btn ${tab === 'teams' ? 'active' : ''}`} onClick={() => setTab('teams')}>
            AI Teams <span style={{ opacity: 0.6, fontWeight: 400, fontSize: '0.82rem', marginLeft: 4 }}>({teams.length})</span>
          </button>
        </div>

        <div className="search-wrapper">
          <span className="search-icon">🔍</span>
          <input
            className="search-input"
            placeholder="Search by name..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      <div className="admin-table-wrapper">
        {loading ? (
          <div className="loading-state"><div className="spinner" /><div>Loading...</div></div>
        ) : (
          <table className="int-table">
            <thead>
              <tr>
                <th>{tab === 'teams' ? 'Team Name' : tab === 'employees' ? 'Employee' : 'Name'}</th>
                <th>Type</th>
                <th>{tab === 'teams' ? 'Team Lead' : tab === 'employees' ? 'Position' : 'Position / Lead'}</th>
                <th>{tab === 'teams' ? 'Members' : tab === 'employees' ? 'AI Model' : 'Model / Members'}</th>
                <th>{tab === 'teams' ? 'Members' : 'Integrations'}</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {renderRows()}
            </tbody>
          </table>
        )}
      </div>

      {selectedEmployee && (
        <EmployeeModal
          employee={selectedEmployee}
          onClose={() => setSelectedEmployee(null)}
          onRefresh={fetchAll}
          onNotify={notify}
        />
      )}
      {selectedTeam && (
        <TeamModal
          team={selectedTeam}
          onClose={() => setSelectedTeam(null)}
          onRefresh={fetchAll}
          onNotify={notify}
        />
      )}
    </div>
  );
}
