const API_BASE = 'http://localhost:8001/api/scans';
const DASHBOARD_BASE = 'http://localhost:5173/report';

let activeUrl = '';
let activeTabId = null;
let currentScanId = null;

document.addEventListener('DOMContentLoaded', async () => {
  const targetUrlEl = document.getElementById('target-url');
  const scanIdEl = document.getElementById('scan-id');
  const scanStatusEl = document.getElementById('scan-status');
  const verdictTagEl = document.getElementById('verdict-tag');
  const progressBarEl = document.getElementById('progress-bar');
  const threatBannerEl = document.getElementById('threat-banner');
  const threatTitleEl = document.getElementById('threat-title');
  const threatDescEl = document.getElementById('threat-desc');
  const btnView = document.getElementById('btn-view');
  const btnScan = document.getElementById('btn-scan');

  // Query active tab
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    if (!tabs || !tabs.length) return;
    const tab = tabs[0];
    activeTabId = tab.id;
    activeUrl = tab.url;

    if (!activeUrl || (!activeUrl.startsWith('http://') && !activeUrl.startsWith('https://'))) {
      targetUrlEl.textContent = activeUrl || 'Internal Browser Page';
      scanStatusEl.textContent = 'UNSUPPORTED';
      btnScan.disabled = true;
      return;
    }

    targetUrlEl.textContent = activeUrl;

    // Check cached scan state
    chrome.storage.local.get([activeUrl], (res) => {
      const cached = res[activeUrl];
      if (cached && cached.status === 'COMPLETED') {
        updateUI(cached);
      } else {
        startScan();
      }
    });
  });

  btnScan.addEventListener('click', () => {
    startScan(true); // Force sandbox on explicit scan button click
  });

  btnView.addEventListener('click', () => {
    if (currentScanId) {
      chrome.tabs.create({ url: `${DASHBOARD_BASE}/${currentScanId}` });
    }
  });

  function startScan(forceSandbox = false) {
    if (!activeUrl || (!activeUrl.startsWith('http://') && !activeUrl.startsWith('https://'))) return;

    scanStatusEl.textContent = 'ANALYZING';
    scanStatusEl.className = 'metric-val status-running';
    progressBarEl.style.width = '30%';

    fetch(API_BASE, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: activeUrl, force_sandbox: forceSandbox })
    })
      .then((r) => r.json())
      .then((data) => {
        currentScanId = data.scan_id;
        scanIdEl.textContent = currentScanId;
        pollStatus(currentScanId);
      })
      .catch((err) => {
        scanStatusEl.textContent = 'OFFLINE';
        scanStatusEl.className = 'metric-val status-idle';
      });
  }

  function pollStatus(scanId) {
    progressBarEl.style.width = '60%';
    fetch(`${API_BASE}/${scanId}/status`)
      .then((r) => r.json())
      .then((statusData) => {
        if (statusData.status === 'COMPLETED') {
          fetch(`${API_BASE}/${scanId}`)
            .then((r) => r.json())
            .then((fullData) => {
              const item = {
                scan_id: scanId,
                url: activeUrl,
                status: 'COMPLETED',
                classification: fullData.final_assessment?.classification || 'BENIGN',
                risk_score: fullData.final_assessment?.risk_score || 0.0,
                dashboard_url: `${DASHBOARD_BASE}/${scanId}`
              };
              chrome.storage.local.set({ [activeUrl]: item });
              updateUI(item);
            });
        } else if (statusData.status === 'FAILED') {
          scanStatusEl.textContent = 'FAILED';
          progressBarEl.style.width = '100%';
        } else {
          scanStatusEl.textContent = statusData.status;
          setTimeout(() => pollStatus(scanId), 1200);
        }
      })
      .catch(() => {
        setTimeout(() => pollStatus(scanId), 1500);
      });
  }

  function updateUI(item) {
    currentScanId = item.scan_id;
    scanIdEl.textContent = item.scan_id || '--';
    scanStatusEl.textContent = item.status || 'COMPLETED';
    scanStatusEl.className = 'metric-val status-done';
    progressBarEl.style.width = '100%';

    const classification = item.classification || 'BENIGN';
    verdictTagEl.textContent = classification;

    const riskPercent = Math.round((item.risk_score || 0) * 100);

    if (classification === 'MALICIOUS') {
      verdictTagEl.className = 'verdict-tag tag-malicious';
      threatBannerEl.className = 'threat-banner';
      threatTitleEl.textContent = 'CRITICAL SECURITY WARNING';
      threatDescEl.textContent = `This website was classified as MALICIOUS (Risk: ${riskPercent}%). Do not submit credentials.`;
    } else if (classification === 'SUSPICIOUS') {
      verdictTagEl.className = 'verdict-tag tag-suspicious';
      threatBannerEl.className = 'threat-banner warn';
      threatTitleEl.textContent = 'SUSPICIOUS WEBSITE WARNING';
      threatDescEl.textContent = `This website exhibited deceptive indicators (Risk: ${riskPercent}%). Exercise extreme caution.`;
    } else {
      verdictTagEl.className = 'verdict-tag tag-benign';
      threatBannerEl.className = 'threat-banner hidden';
    }

    btnView.disabled = false;
  }
});
