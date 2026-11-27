# SentinelNet Browser Extension

The SentinelNet Browser Extension is the **automatic URL acquisition and monitoring layer** for the SentinelNet cybersecurity platform.

## Features
- **Automatic URL Acquisition**: Captures browser navigation on HTTP and HTTPS protocols.
- **Protocol Filtering**: Automatically ignores internal browser pages (chrome://, edge://, bout:, ile://).
- **Live SOC Threat Badging**:
  - ...: Scan initiated / queued
  - RUN: Dynamic behavioral analysis in progress
  - SAFE: Verified benign URL (Green)
  - WARN: Suspicious / deceptive indicators detected (Amber)
  - MAL: Confirmed malicious / credential theft threat (Red)
- **Instant Warning Modal**: Displays warning dialog for suspicious/malicious pages with risk score.
- **One-Click SOC Analysis**: 'View SOC Analysis' button opens the detailed investigation view on the web dashboard.

## Loading in Chromium / Chrome / Edge
1. Open your browser and navigate to chrome://extensions (or edge://extensions).
2. Enable **Developer mode** (toggle in the top-right or sidebar).
3. Click **Load unpacked**.
4. Select the directory:
   C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\extension
5. The extension icon will appear in the toolbar.
