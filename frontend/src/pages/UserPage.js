import React, { useState, useEffect, useCallback } from 'react';
import { getIntegrations, toggleStatus, saveIntegrationKey, deleteIntegrationKey } from '../api/integrations';
import { getProfile } from '../api/auth';
import IntegrationCard from '../components/IntegrationCard';
import SearchBar from '../components/SearchBar';

function Toast({ message, type, onDone }) {
  useEffect(() => {
    const t = setTimeout(onDone, 2800);
    return () => clearTimeout(t);
  }, [onDone]);
  return <div className={`toast ${type}`}>{message}</div>;
}

export default function UserPage() {
  const [tab, setTab]             = useState('subscribed');
  const [items, setItems]         = useState([]);
  const [search, setSearch]       = useState('');
  const [loading, setLoading]     = useState(true);
  const [toggling, setToggling]   = useState(false);
  const [toast, setToast]         = useState(null);
  const [platformKeys, setPlatformKeys] = useState({});

  const notify = (message, type = 'success') => setToast({ message, type });

  // ── Fetch user profile to get platform_keys ─────────────────────────────
  const fetchProfile = useCallback(async () => {
    try {
      const profile = await getProfile();
      setPlatformKeys(profile.platform_keys || {});
    } catch {
      // Not critical — silently ignore if unauthenticated
    }
  }, []);

  // ── Fetch integrations ──────────────────────────────────────────────────
  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const params = { ...(search ? { search } : {}) };
      if (tab === 'new') params.status = 'enable';

      const res = await getIntegrations(params);
      let data = res.data.results ?? res.data;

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

  // Initial load
  useEffect(() => {
    fetchProfile();
  }, [fetchProfile]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // Switch tabs: clear search
  const handleTabSwitch = (newTab) => {
    setTab(newTab);
    setSearch('');
  };

  // ── Toggle integration status ────────────────────────────────────────────
  const handleToggle = async (id, newStatus) => {
    setToggling(true);
    try {
      await toggleStatus(id, newStatus);
      const messages = {
        active:   'Integration enabled and added to Subscribed ✓',
        deactive: 'Integration unsubscribed.',
      };
      notify(messages[newStatus] || 'Status updated.');
      fetchData();
    } catch (err) {
      notify('Failed to update status.', 'error');
    } finally {
      setToggling(false);
    }
  };

  // ── Save integration API key ─────────────────────────────────────────────
  const handleSaveKey = async (keyName, keyValue, integrationId) => {
    await saveIntegrationKey(keyName, keyValue, integrationId);
    // Refresh profile so the "key saved" badge updates immediately
    const profile = await getProfile();
    setPlatformKeys(profile.platform_keys || {});
    notify('API key saved successfully ✓');
  };

  // ── Delete integration API key ───────────────────────────────────────────
  const handleDeleteKey = async (keyName) => {
    await deleteIntegrationKey(keyName);
    const profile = await getProfile();
    setPlatformKeys(profile.platform_keys || {});
    notify('API key removed.');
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
                onSaveKey={handleSaveKey}
                onDeleteKey={handleDeleteKey}
                loading={toggling}
                platformKeys={platformKeys}
              />
            ))
          )}
        </div>
      )}
    </div>
  );
}
