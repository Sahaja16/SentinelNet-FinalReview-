const API_BASE = 'http://localhost:8001/api/scans';
const DASHBOARD_BASE = 'http://localhost:5173/report';

function isValidUrl(url) {
  if (!url) return false;
  return url.startsWith('http://') || url.startsWith('https://');
}

function updateBadge(tabId, text, color) {
  if (!tabId) return;
  chrome.action.setBadgeText({ text, tabId });
  if (color) {
    chrome.action.setBadgeBackgroundColor({ color, tabId });
  }
}

async function triggerScan(url, tabId, forceSandbox = false) {
  if (!isValidUrl(url)) return;

  // Set pending indicator
  updateBadge(tabId, '...', '#d97706');

  try {
    const response = await fetch(API_BASE, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url, force_sandbox: forceSandbox })
    });

    if (!response.ok) {
      updateBadge(tabId, 'ERR', '#6b7280');
      return;
    }

    const data = await response.json();
    const scanId = data.scan_id;

    // Cache initial scan state
    chrome.storage.local.set({
      [url]: {
        scan_id: scanId,
        url: url,
        status: 'ANALYZING',
        tab_id: tabId
      }
    });

    pollScanStatus(scanId, url, tabId);
  } catch (err) {
    console.error('SentinelNet background acquisition error:', err);
    updateBadge(tabId, 'OFF', '#6b7280');
  }
}

async function pollScanStatus(scanId, url, tabId, attempt = 0) {
  if (attempt > 30) {
    updateBadge(tabId, 'TIME', '#6b7280');
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/${scanId}/status`);
    if (!res.ok) {
      setTimeout(() => pollScanStatus(scanId, url, tabId, attempt + 1), 1500);
      return;
    }

    const statusData = await res.json();

    if (statusData.status === 'COMPLETED') {
      const classification = statusData.classification || 'BENIGN';
      const riskScore = statusData.risk_score || 0.0;

      let badgeText = 'SAFE';
      let badgeColor = '#10B981';

      if (classification === 'MALICIOUS') {
        badgeText = 'MAL';
        badgeColor = '#EF4444';
      } else if (classification === 'SUSPICIOUS') {
        badgeText = 'WARN';
        badgeColor = '#F59E0B';
      }

      updateBadge(tabId, badgeText, badgeColor);

      // Update storage with valid dashboard link
      chrome.storage.local.set({
        [url]: {
          scan_id: scanId,
          url: url,
          status: 'COMPLETED',
          classification: classification,
          risk_score: riskScore,
          dashboard_url: `${DASHBOARD_BASE}/${scanId}`
        }
      });
    } else if (statusData.status === 'FAILED') {
      updateBadge(tabId, 'FAIL', '#EF4444');
    } else {
      // In progress
      updateBadge(tabId, 'RUN', '#3B82F6');
      setTimeout(() => pollScanStatus(scanId, url, tabId, attempt + 1), 1200);
    }
  } catch (err) {
    setTimeout(() => pollScanStatus(scanId, url, tabId, attempt + 1), 1500);
  }
}

// Navigation event listener for automatic URL capture
chrome.webNavigation.onCommitted.addListener((details) => {
  if (details.frameId === 0 && isValidUrl(details.url)) {
    chrome.storage.local.get([details.url], (result) => {
      const existing = result[details.url];
      if (!existing || existing.status === 'FAILED') {
        triggerScan(details.url, details.tabId);
      } else if (existing.classification) {
        const badgeText = existing.classification === 'MALICIOUS' ? 'MAL' : existing.classification === 'SUSPICIOUS' ? 'WARN' : 'SAFE';
        const badgeColor = existing.classification === 'MALICIOUS' ? '#EF4444' : existing.classification === 'SUSPICIOUS' ? '#F59E0B' : '#10B981';
        updateBadge(details.tabId, badgeText, badgeColor);
      }
    });
  }
});

// Message listener for popup requests
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === 'TRIGGER_MANUAL_SCAN') {
    triggerScan(request.url, request.tabId, request.forceSandbox || false);
    sendResponse({ status: 'initiated' });
  }
  return true;
});
