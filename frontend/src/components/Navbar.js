import React from 'react';

export default function Navbar({ view, setView }) {
  return (
    <nav className="navbar">
      <div className="navbar-brand">
        Integration<span>Hub</span>
      </div>
      <div className="navbar-links">
        <button
          className={`nav-btn ${view === 'user' ? 'active' : ''}`}
          onClick={() => setView('user')}
        >
          User View
        </button>
        <button
          className={`nav-btn ${view === 'admin' ? 'active' : ''}`}
          onClick={() => setView('admin')}
        >
          Admin Panel
        </button>
      </div>
    </nav>
  );
}
