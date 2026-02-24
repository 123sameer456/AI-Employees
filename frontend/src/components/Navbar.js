import React, { useState, useRef, useEffect } from 'react';

export default function Navbar({ view, setView }) {
  const [createOpen, setCreateOpen] = useState(false);
  const dropRef = useRef();

  useEffect(() => {
    const handler = (e) => {
      if (dropRef.current && !dropRef.current.contains(e.target)) {
        setCreateOpen(false);
      }
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  const handleNav = (page) => {
    setView(page);
    setCreateOpen(false);
  };

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        Integration<span>Hub</span>
      </div>

      <div className="navbar-links">
        <button
          className={`nav-btn ${view === 'user' ? 'active' : ''}`}
          onClick={() => handleNav('user')}
        >
          Integrations
        </button>

        <button
          className={`nav-btn ${view === 'employees' ? 'active' : ''}`}
          onClick={() => handleNav('employees')}
        >
          All Employees
        </button>

        {/* Create dropdown */}
        <div style={{ position: 'relative' }} ref={dropRef}>
          <button
            className={`nav-btn ${view === 'create-employee' ? 'active' : ''}`}
            onClick={() => setCreateOpen((o) => !o)}
            style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}
          >
            + Create
            <span style={{
              fontSize: '0.7rem',
              transform: createOpen ? 'rotate(180deg)' : 'rotate(0deg)',
              transition: 'transform 0.18s',
              display: 'inline-block',
            }}>▼</span>
          </button>

          {createOpen && (
            <div style={{
              position: 'absolute', top: 'calc(100% + 8px)', right: 0,
              background: 'white', border: '1.5px solid var(--color-border)',
              borderRadius: 12, boxShadow: 'var(--shadow-hover)',
              minWidth: 200, zIndex: 500, overflow: 'hidden',
            }}>
              <button
                onClick={() => handleNav('create-employee')}
                style={{
                  display: 'flex', alignItems: 'center', gap: '0.75rem',
                  width: '100%', padding: '0.85rem 1.1rem',
                  background: 'none', border: 'none', cursor: 'pointer',
                  fontFamily: 'var(--font)', fontSize: '0.9rem', fontWeight: 600,
                  color: 'var(--color-heading)', textAlign: 'left',
                  borderBottom: '1px solid var(--color-border)', transition: 'background 0.15s',
                }}
                onMouseEnter={(e) => e.currentTarget.style.background = 'var(--color-card)'}
                onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
              >
                <span style={{
                  width: 32, height: 32, borderRadius: 8,
                  background: 'var(--color-tab-bg)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '1rem', flexShrink: 0,
                }}>🤖</span>
                <div>
                  <div>Create AI Employee</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--color-text)', fontWeight: 400 }}>
                    Hire an AI team member
                  </div>
                </div>
              </button>

              <button
                disabled
                style={{
                  display: 'flex', alignItems: 'center', gap: '0.75rem',
                  width: '100%', padding: '0.85rem 1.1rem',
                  background: 'none', border: 'none', cursor: 'not-allowed',
                  fontFamily: 'var(--font)', fontSize: '0.9rem', fontWeight: 600,
                  color: 'var(--color-text)', textAlign: 'left', opacity: 0.5,
                }}
              >
                <span style={{
                  width: 32, height: 32, borderRadius: 8,
                  background: 'var(--color-tab-bg)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '1rem', flexShrink: 0,
                }}>👥</span>
                <div>
                  <div>Create AI Team</div>
                  <div style={{ fontSize: '0.75rem', fontWeight: 400 }}>Coming soon</div>
                </div>
              </button>
            </div>
          )}
        </div>

        <button
          className={`nav-btn ${view === 'admin' ? 'active' : ''}`}
          onClick={() => handleNav('admin')}
        >
          Admin
        </button>
      </div>
    </nav>
  );
}
