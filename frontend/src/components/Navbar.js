import React, { useState, useRef, useEffect } from 'react';

export default function Navbar({ view, setView, userProfile, onLogout }) {
  const [profileOpen, setProfileOpen] = useState(false);
  const profileRef = useRef();

  useEffect(() => {
    const handler = (e) => {
      if (profileRef.current && !profileRef.current.contains(e.target)) setProfileOpen(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  const handleNav = (page) => { setView(page); };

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


         {/* Calendar */}
          <button
            className={`nav-btn ${view === 'calendar' ? 'active' : ''}`}
            onClick={() => handleNav('calendar')}
            style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}
          >
            📅 Calendar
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
