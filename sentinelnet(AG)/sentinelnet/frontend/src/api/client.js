const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api/scans';

async function safeFetch(url, options = {}) {
  try {
    return await fetch(url, options);
  } catch (err) {
    if (err.name === 'TypeError' || (err.message && err.message.includes('fetch'))) {
      throw new Error(
        'Unable to connect to SentinelNet API at http://localhost:8001. Please ensure the backend server is running.'
      );
    }
    throw err;
  }
}

export async function createScan(url, forceSandbox = false, sync = false) {
  const endpoint = sync ? `${API_BASE}?sync=true` : API_BASE;
  const res = await safeFetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url, force_sandbox: forceSandbox })
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || `Scan creation failed (${res.status})`);
  }
  return res.json();
}

export async function getScans(limit = 50, offset = 0) {
  const res = await safeFetch(`${API_BASE}?limit=${limit}&offset=${offset}`);
  if (!res.ok) throw new Error('Failed to fetch scans list');
  return res.json();
}

export async function getScan(scanId) {
  const res = await safeFetch(`${API_BASE}/${scanId}`);
  if (!res.ok) throw new Error(`Failed to load scan ${scanId}`);
  return res.json();
}

export async function getScanStatus(scanId) {
  const res = await safeFetch(`${API_BASE}/${scanId}/status`);
  if (!res.ok) throw new Error(`Failed to check status for ${scanId}`);
  return res.json();
}

export function getEvidenceUrl(scanId, filename) {
  return `${API_BASE}/${scanId}/evidence/${filename}`;
}
