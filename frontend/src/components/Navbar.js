import React, { useState, useRef, useEffect } from 'react';

export default function Navbar({ view, setView, userProfile, onLogout }) {
  const [createOpen, setCreateOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const dropRef = useRef();
  const profileRef = useRef();

  useEffect(() => {
    const handler = (e) => {
      if (dropRef.current && !dropRef.current.contains(e.target)) setCreateOpen(false);
      if (profileRef.current && !profileRef.current.contains(e.target)) setProfileOpen(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  const handleNav = (page) => { setView(page); setCreateOpen(false); };

  return (
    <nav className="navbar">
      <div className="navbar-brand">Integration<span>Hub</span></div>
      <div className="navbar-links">

        <button className={`nav-btn ${view === 'user' ? 'active' : ''}`} onClick={() => handleNav('user')}>
          Integrations
        </button>

        <button className={`nav-btn ${view === 'employees' ? 'active' : ''}`} onClick={() => handleNav('employees')}>
          All Employees
        </button>

        {/* Meeting Room */}
        <button
          className={`nav-btn ${view === 'meeting' ? 'active' : ''}`}
          onClick={() => handleNav('meeting')}
          style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}
        >
          💬 Meeting
        </button>

        {/* Create dropdown */}
        <div style={{ position: 'relative' }} ref={dropRef}>
          <button
            className={`nav-btn ${(view === 'create-employee' || view === 'create-team') ? 'active' : ''}`}
            onClick={() => setCreateOpen((o) => !o)}
            style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}
          >
            + Create
            <span style={{ fontSize: '0.7rem', transform: createOpen ? 'rotate(180deg)' : 'rotate(0deg)', transition: 'transform 0.18s', display: 'inline-block' }}>▼</span>
          </button>

          {createOpen && (
            <div style={{ position: 'absolute', top: 'calc(100% + 8px)', right: 0, background: 'white', border: '1.5px solid var(--color-border)', borderRadius: 12, boxShadow: 'var(--shadow-hover)', minWidth: 210, zIndex: 500, overflow: 'hidden' }}>
              <button
                onClick={() => handleNav('create-employee')}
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
                onClick={() => handleNav('create-team')}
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
        
         {/* Calendar */}
          <button
            className={`nav-btn ${view === 'calendar' ? 'active' : ''}`}
            onClick={() => handleNav('calendar')}
            style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}
          >
            📅 Calendar
          </button>
        <button className={`nav-btn ${view === 'admin' ? 'active' : ''}`} onClick={() => handleNav('admin')}>
          Admin
        </button>

        {/* Profile Dropdown */}
        <div style={{ position: 'relative', marginLeft: '0.5rem' }} ref={profileRef}>
          <button
            onClick={() => setProfileOpen((o) => !o)}
            style={{
              background: 'none', border: '2px solid transparent', padding: 2,
              borderRadius: '50%', cursor: 'pointer', display: 'flex', alignItems: 'center',
              justifyContent: 'center', transition: 'border-color 0.2s',
              borderColor: profileOpen ? 'var(--color-primary)' : 'transparent'
            }}
          >
            {userProfile?.agency_logo_url ? (
              <img src={userProfile.agency_logo_url} alt="Profile" style={{ width: 34, height: 34, borderRadius: '50%', objectFit: 'cover' }} />
            ) : (
              <div style={{ width: 34, height: 34, borderRadius: '50%', background: 'var(--color-primary)', color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold', fontSize: '1rem' }}>
                {userProfile?.username?.charAt(0).toUpperCase() || 'U'}
              </div>
            )}
          </button>

          {profileOpen && (
            <div style={{ position: 'absolute', top: 'calc(100% + 8px)', right: 0, background: 'white', border: '1.5px solid var(--color-border)', borderRadius: 12, boxShadow: 'var(--shadow-hover)', minWidth: 160, zIndex: 500, overflow: 'hidden' }}>
              <button
                onClick={() => { handleNav('profile'); setProfileOpen(false); }}
                style={{ display: 'block', width: '100%', padding: '0.85rem 1.1rem', background: 'none', border: 'none', cursor: 'pointer', fontFamily: 'var(--font)', fontSize: '0.9rem', fontWeight: 600, color: 'var(--color-heading)', textAlign: 'left', borderBottom: '1px solid var(--color-border)', transition: 'background 0.15s' }}
                onMouseEnter={(e) => e.currentTarget.style.background = 'var(--color-card)'}
                onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
              >
                ⚙️ Profile Settings
              </button>
              <button
                onClick={() => { handleNav('media-vault'); setProfileOpen(false); }}
                style={{ display: 'block', width: '100%', padding: '0.85rem 1.1rem', background: 'none', border: 'none', cursor: 'pointer', fontFamily: 'var(--font)', fontSize: '0.9rem', fontWeight: 600, color: 'var(--color-heading)', textAlign: 'left', borderBottom: '1px solid var(--color-border)', transition: 'background 0.15s' }}
                onMouseEnter={(e) => e.currentTarget.style.background = 'var(--color-card)'}
                onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
              >
                📂 Media Vault
              </button>
              <button
                onClick={() => { setProfileOpen(false); onLogout && onLogout(); }}
                style={{ display: 'block', width: '100%', padding: '0.85rem 1.1rem', background: 'none', border: 'none', cursor: 'pointer', fontFamily: 'var(--font)', fontSize: '0.9rem', fontWeight: 600, color: '#e84c3d', textAlign: 'left', transition: 'background 0.15s' }}
                onMouseEnter={(e) => e.currentTarget.style.background = 'var(--color-card)'}
                onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
              >
                Sign out
              </button>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}
