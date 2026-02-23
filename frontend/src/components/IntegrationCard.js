import React from 'react';

export default function IntegrationCard({ item, tab, onToggle, loading }) {
  const logoEl = item.logo_url ? (
    <img src={item.logo_url} alt={item.heading} />
  ) : (
    <span>🔌</span>
  );

  const renderFooter = () => {
    if (tab === 'subscribed') {
      // Shows active + deactive cards
      return (
        <div className="card-footer">
          <span className={`status-badge ${item.status}`}>{item.status}</span>

          {item.status === 'active' && (
            <button
              className="btn btn-danger btn-sm"
              disabled={loading}
              onClick={() => onToggle(item.id, 'deactive')}
            >
              Unsubscribe
            </button>
          )}

          {item.status === 'deactive' && (
            <button
              className="btn btn-success btn-sm"
              disabled={loading}
              onClick={() => onToggle(item.id, 'active')}
            >
              Subscribe
            </button>
          )}
        </div>
      );
    }

    // New Integration tab — only 'enable' status cards
    return (
      <div className="card-footer">
        <span className="status-badge enable">Available</span>
        <button
          className="btn btn-info btn-sm"
          disabled={loading}
          onClick={() => onToggle(item.id, 'active')}
        >
          Enable
        </button>
      </div>
    );
  };

  return (
    <div className="int-card">
      <div className="card-logo">{logoEl}</div>
      <div className="card-heading">{item.heading}</div>
      <div className="card-paragraph">{item.paragraph}</div>
      {renderFooter()}
    </div>
  );
}
