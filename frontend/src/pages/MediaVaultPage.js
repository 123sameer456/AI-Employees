import React, { useState, useEffect, useRef } from 'react';
import { getMedia, uploadMedia, deleteMedia } from '../api/media';
import './MediaVaultPage.css';

export default function MediaVaultPage() {
  const [media, setMedia] = useState([]);
  const [tab, setTab] = useState('all'); // all, image, video
  const [selectedIds, setSelectedIds] = useState(new Set());
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [modalIndex, setModalIndex] = useState(null);
  const [copiedStates, setCopiedStates] = useState({});
  const [deleteConfirm, setDeleteConfirm] = useState(null);
  const fileInputRef = useRef(null);
  
  const fetchMedia = async () => {
    setLoading(true);
    try {
      const { data } = await getMedia();
      setMedia(data);
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };
  
  useEffect(() => {
    fetchMedia();
  }, []);

  const handleFileUpload = async (e) => {
    const files = Array.from(e.target.files);
    if (files.length === 0) return;
    
    setUploading(true);
    const promises = files.map(file => {
      let mediaType = 'image';
      if (file.type.startsWith('video/')) mediaType = 'video';
      
      const formData = new FormData();
      formData.append('file', file);
      formData.append('media_type', mediaType);
      
      return uploadMedia(formData);
    });
    
    try {
      await Promise.all(promises);
      fetchMedia();
    } catch (err) {
      alert('Some uploads failed');
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };
  
  const confirmDelete = async () => {
    if (!deleteConfirm) return;
    
    try {
      if (deleteConfirm.type === 'single') {
        await deleteMedia(deleteConfirm.id);
        if (selectedIds.has(deleteConfirm.id)) {
          const newSelected = new Set(selectedIds);
          newSelected.delete(deleteConfirm.id);
          setSelectedIds(newSelected);
        }
      } else if (deleteConfirm.type === 'bulk') {
        const promises = Array.from(selectedIds).map(id => deleteMedia(id));
        await Promise.all(promises);
        setSelectedIds(new Set());
      }
      fetchMedia();
    } catch (e) {
      alert('Delete failed for one or more items.');
    } finally {
      setDeleteConfirm(null);
    }
  };

  const toggleSelect = (id) => {
    const newSelected = new Set(selectedIds);
    if (newSelected.has(id)) newSelected.delete(id);
    else newSelected.add(id);
    setSelectedIds(newSelected);
  };

  const copyToClipboard = (text, btnId) => {
    navigator.clipboard.writeText(text);
    setCopiedStates(prev => ({ ...prev, [btnId]: true }));
    setTimeout(() => {
      setCopiedStates(prev => ({ ...prev, [btnId]: false }));
    }, 2000);
  };

  const copySelectedPaths = () => {
    const selectedMedia = media.filter(m => selectedIds.has(m.id));
    if (selectedMedia.length === 0) return;
    const paths = selectedMedia.map(m => m.file_url).join('\n');
    copyToClipboard(paths, 'bulk');
  };

  const filteredMedia = media.filter(m => tab === 'all' || m.media_type === tab);

  return (
    <div className="page-container media-vault-page">
      <div className="media-vault-header">
        <div>
          <h2>📂 Media Vault</h2>
          <p>Manage and store your private images and videos.</p>
        </div>
        <div className="header-actions">
          {selectedIds.size > 0 && (
            <>
              <button className="btn-secondary" onClick={copySelectedPaths}>
                {copiedStates['bulk'] ? '✅ Copied!' : `📋 Copy Selected Paths (${selectedIds.size})`}
              </button>
              <button className="btn-secondary delete-btn-header" onClick={() => setDeleteConfirm({ type: 'bulk' })}>
                🗑️ Delete Selected
              </button>
            </>
          )}
          <input
            type="file"
            multiple
            ref={fileInputRef}
            onChange={handleFileUpload}
            style={{ display: 'none' }}
            accept="image/*,video/*"
          />
          <button className="btn-upload-beautiful" onClick={() => fileInputRef.current.click()} disabled={uploading}>
            <span className="upload-icon">☁️</span>
            {uploading ? 'Uploading...' : 'Upload Media'}
          </button>
        </div>
      </div>

      <div className="media-tabs">
        <button className={tab === 'all' ? 'active' : ''} onClick={() => setTab('all')}>All Files</button>
        <button className={tab === 'image' ? 'active' : ''} onClick={() => setTab('image')}>Images</button>
        <button className={tab === 'video' ? 'active' : ''} onClick={() => setTab('video')}>Videos</button>
      </div>

      {loading ? (
        <div className="loading-state">Loading your vault...</div>
      ) : filteredMedia.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon" style={{ fontSize: '3rem', marginBottom: '1rem' }}>📁</div>
          <h3>No media found</h3>
          <p style={{ color: 'var(--color-text)' }}>Upload some files to get started.</p>
        </div>
      ) : (
        <div className="media-grid">
          {filteredMedia.map(m => (
            <div key={m.id} className={`media-card ${selectedIds.has(m.id) ? 'selected' : ''}`}>
              <div className="media-preview" onClick={() => {
                const idx = filteredMedia.findIndex(x => x.id === m.id);
                setModalIndex(idx);
              }}>
                {m.media_type === 'image' ? (
                  <img src={m.file_url} alt="media" />
                ) : (
                  <video src={m.file_url} controls={false} />
                )}
                <div className="checkbox-overlay" onClick={(e) => e.stopPropagation()}>
                  <input
                    type="checkbox"
                    checked={selectedIds.has(m.id)}
                    onChange={() => toggleSelect(m.id)}
                  />
                </div>
              </div>
              <div className="media-actions">
                <button className="action-btn" onClick={() => copyToClipboard(m.file_url, m.id)} title="Copy Path">
                  {copiedStates[m.id] ? '✅ Copied!' : '📋 Copy Path'}
                </button>
                <button className="action-btn delete-btn" onClick={() => setDeleteConfirm({ type: 'single', id: m.id })} title="Delete">
                  🗑️
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {modalIndex !== null && filteredMedia[modalIndex] && (
        <div className="media-modal-overlay" onClick={() => setModalIndex(null)}>
          <div className="media-modal-content" onClick={e => e.stopPropagation()}>
            <button className="media-modal-close" onClick={() => setModalIndex(null)}>×</button>
            <button className="modal-nav left" onClick={(e) => { e.stopPropagation(); setModalIndex((modalIndex - 1 + filteredMedia.length) % filteredMedia.length); }}>‹</button>
            
            {filteredMedia[modalIndex].media_type === 'image' ? (
              <img src={filteredMedia[modalIndex].file_url} alt="Expanded Media" />
            ) : (
              <video src={filteredMedia[modalIndex].file_url} controls autoPlay />
            )}
            
            <button className="modal-nav right" onClick={(e) => { e.stopPropagation(); setModalIndex((modalIndex + 1) % filteredMedia.length); }}>›</button>
          </div>
        </div>
      )}

      {deleteConfirm && (
        <div className="media-modal-overlay" onClick={() => setDeleteConfirm(null)}>
          <div className="delete-modal-content" onClick={e => e.stopPropagation()}>
            <h3>Confirm Deletion</h3>
            <p>
              Are you sure you want to delete {deleteConfirm.type === 'bulk' ? `these ${selectedIds.size} items` : 'this item'}? 
              This cannot be undone.
            </p>
            <div className="delete-modal-actions">
              <button className="btn-secondary" onClick={() => setDeleteConfirm(null)}>Cancel</button>
              <button className="btn-primary delete-confirm-btn" onClick={confirmDelete}>Delete</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
