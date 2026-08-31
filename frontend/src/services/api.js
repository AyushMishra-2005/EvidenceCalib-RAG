const API_BASE = '/api';

export const api = {
  uploadDocument: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_BASE}/documents/upload`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      const error = await res.json();
      throw new Error(error.error || 'Upload failed');
    }
    return res.json();
  },

  analyzeClaim: async (documentId, claim) => {
    const res = await fetch(`${API_BASE}/documents/${documentId}/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ claim }),
    });
    if (!res.ok) {
      const error = await res.json();
      throw new Error(error.error || 'Analysis failed');
    }
    return res.json();
  },

  getDocument: async (documentId) => {
    const res = await fetch(`${API_BASE}/documents/${documentId}`);
    if (!res.ok) {
      const error = await res.json();
      throw new Error(error.error || 'Failed to fetch document');
    }
    return res.json();
  },

  getHistory: async (documentId) => {
    const res = await fetch(`${API_BASE}/documents/${documentId}/history`);
    if (!res.ok) {
      const error = await res.json();
      throw new Error(error.error || 'Failed to fetch history');
    }
    return res.json();
  },

  getImageUrl: (imagePath) => {

    if (!imagePath) return null;

    const normalizedPath = imagePath.replace(/\\/g, '/');

    const filename = normalizedPath.split('/').pop();

    if (!filename) return null;

    return `${API_BASE}/images/${filename}`;
  }
};