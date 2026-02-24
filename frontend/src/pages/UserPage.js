import React, { useState, useEffect, useCallback } from 'react';
import { getIntegrations, toggleStatus } from '../api/integrations';
import IntegrationCard from '../components/IntegrationCard';
import SearchBar from '../components/SearchBar';
import ConnectModal from '../components/ConnectModal';

function Toast({ message, type, onDone }) {
  useEffect(() => {
    const t = setTimeout(onDone, 2800);
    return () => clearTimeout(t);
  }, [onDone]);
  return <div className={`toast ${type}`}>{message}</div>;
}

export default function UserPage() {
  const [tab, setTab] = useState('subscribed');
  const [items, setItems] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [toggling, setToggling] = useState(false);
  const [toast, setToast] = useState(null);
  const [connectTarget, setConnectTarget] = useState(null); // holds the item to connect

  const notify = (message, type = 'success') => setToast({ message, type });

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      // For subscribed tab: fetch active + deactive (no status filter, then filter client-side)
      // For new tab: fetch only enable
      const params = { ...(search ? { search } : {}) };
      if (tab === 'new') params.status = 'enable';

      const res = await getIntegrations(params);
      let data = res.data.results ?? res.data;

      // Filter subscribed tab to only show active + deactive
      if (tab === 'subscribed') {
        data = data.filter((d) => d.status === 'active' || d.status === 'deactive');
      }

      setItems(data);
    } catch {
      notify('Failed to load integrations.', 'error');
    } finally {
      setLoading(false);
    }
  }, [tab, search]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // Switch tabs: clear search
  const handleTabSwitch = (newTab) => {
    setTab(newTab);
    setSearch('');
  };

  const handleToggle = async (id, newStatus) => {
  // If enabling (enable -> active), show the connect modal first
  if (newStatus === 'active') {
    const item = items.find((i) => i.id === id);
    setConnectTarget(item);   // open connect modal instead
    return;
  }

  // For subscribe/unsubscribe (active <-> deactive), proceed directly
  setToggling(true);
  try {
    await toggleStatus(id, newStatus);
    const messages = {
      deactive: 'Integration unsubscribed.',
    };
    notify(messages[newStatus] || 'Status updated.');
    fetchData();
  } catch {
    notify('Failed to update status.', 'error');
  } finally {
    setToggling(false);
  }
};

const handleConnect = async () => {
  if (!connectTarget) return;
  setConnectTarget(null);     // close modal

  // Now actually toggle the status in DB
  setToggling(true);
  try {
    await toggleStatus(connectTarget.id, 'active');
    notify('Integration enabled and added to Subscribed ✓');
    fetchData();
  } catch {
    notify('Failed to enable integration.', 'error');
  } finally {
    setToggling(false);
  }
};

  const tabLabels = {
    subscribed: 'Subscribed Integrations',
    new: 'New Integration',
  };

  return (
    <div className="page-container">
      {toast && (
        <Toast message={toast.message} type={toast.type} onDone={() => setToast(null)} />
      )}

      <div className="page-header">
        <div>
          <h1 className="page-title">{tabLabels[tab]}</h1>
          <p className="page-subtitle">
            {tab === 'subscribed'
              ? 'Manage your active integrations'
              : 'Discover and enable new integrations'}
          </p>
        </div>
        <SearchBar
          value={search}
          onChange={setSearch}
          placeholder="Search integrations..."
        />
      </div>

      <div className="tabs-container">
        <button
          className={`tab-btn ${tab === 'subscribed' ? 'active' : ''}`}
          onClick={() => handleTabSwitch('subscribed')}
        >
          Subscribed Integrations
        </button>
        <button
          className={`tab-btn ${tab === 'new' ? 'active' : ''}`}
          onClick={() => handleTabSwitch('new')}
        >
          New Integration
        </button>
      </div>

      {loading ? (
        <div className="loading-state">
          <div className="spinner" />
          <div>Loading integrations...</div>
        </div>
      ) : (
        <div className="cards-grid">
          {items.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">
                {tab === 'subscribed' ? '📭' : '🔍'}
              </div>
              <h3>
                {tab === 'subscribed'
                  ? 'No subscribed integrations yet'
                  : 'No new integrations found'}
              </h3>
              <p>
                {tab === 'subscribed'
                  ? 'Go to "New Integration" tab to enable integrations.'
                  : search
                  ? 'Try a different search term.'
                  : 'No integrations available at the moment.'}
              </p>
            </div>
          ) : (
            items.map((item) => (
              <IntegrationCard
                key={item.id}
                item={item}
                tab={tab}
                onToggle={handleToggle}
                loading={toggling}
              />
            ))
          )}
        </div>
      )}

      {connectTarget && (
        <ConnectModal
          item={connectTarget}
          onClose={() => setConnectTarget(null)}
          onConnect={handleConnect}
        />
      )}
    </div>
  );
}
