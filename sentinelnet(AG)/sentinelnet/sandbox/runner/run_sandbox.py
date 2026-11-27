"""Capture real page, DOM, redirect, and network evidence with Playwright."""

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


MAX_STORED_REQUESTS = 500


def get_iso_timestamp():
    return datetime.now(timezone.utc).isoformat()


def get_domain(url: str) -> str:
    try:
        return (urlparse(url).hostname or "").lower()
    except Exception:
        return ""


def classify_failure(reason: str, http_status=None) -> str:
    message = (reason or "").lower()
    if http_status in (403, 429) or any(term in message for term in ("access denied", "captcha", "blocked")):
        return "BLOCKED"
    if "timeout" in message or "timed out" in message:
        return "NAVIGATION_TIMEOUT"
    if any(term in message for term in ("name_not_resolved", "name or service not known", "getaddrinfo", "nxdomain")):
        return "DNS_FAILURE"
    if any(term in message for term in ("ssl", "cert_", "certificate", "tls")):
        return "TLS_ERROR"
    if any(term in message for term in ("browser has been closed", "target closed", "chromium")):
        return "BROWSER_CRASH"
    return "INFRASTRUCTURE"


def main():
    parser = argparse.ArgumentParser(description="SentinelNet Playwright Dynamic Sandbox")
    parser.add_argument("--url", required=True, help="HTTP or HTTPS URL to inspect")
    parser.add_argument("--output-dir", required=True, help="Directory for raw evidence artifacts")
    parser.add_argument("--timeout", type=int, default=25, help="Navigation timeout in seconds")
    args = parser.parse_args()

    parsed_target = urlparse(args.url)
    if parsed_target.scheme not in {"http", "https"} or not parsed_target.hostname:
        parser.error("--url must be an absolute HTTP or HTTPS URL")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    start_time = time.time()
    submitted_domain = get_domain(args.url)

    network_requests = []
    request_records = {}
    event_timeline = []
    behavioral_actions = []
    capture_warnings = []
    security_headers = {}
    redirect_chain = [args.url]
    counters = {
        "requests": 0,
        "external_requests": 0,
        "successful_requests": 0,
        "failed_requests": 0,
    }

    result = {
        "submitted_url": args.url,
        "final_url": "",
        "page_title": "",
        "http_status": None,
        "browser_started": False,
        "page_content_captured": False,
        "network_capture_available": False,
        "status": "UNAVAILABLE",
        "failure_reason": None,
        "duration_seconds": 0.0,
        "redirect_count": 0,
        "redirect_chain": redirect_chain,
        "network_request_count": 0,
        "external_network_requests": 0,
        "successful_network_requests": 0,
        "failed_network_requests": 0,
        "network_requests_truncated": False,
        "forms_detected": 0,
        "external_forms": 0,
        "password_fields": 0,
        "payment_fields": 0,
        "scripts_detected": 0,
        "external_domains": [],
        "screenshot_saved": False,
        "screenshot_error": None,
        "html_saved": False,
        "page_text": "",
        "page_metadata": {},
        "links": [],
        "forms_detail": [],
        "scripts_detail": [],
        "images_detail": [],
        "iframes_detail": [],
        "cookies_count": 0,
        "cookies_detail": [],
        "storage_keys": {},
        "security_headers": security_headers,
        "behavioral_actions": behavioral_actions,
        "capture_warnings": capture_warnings,
        "error": None,
    }

    def record_event(event_type: str, description: str, severity: str = "info"):
        event_timeline.append({
            "id": f"event-{len(event_timeline) + 1}",
            "timestamp": get_iso_timestamp(),
            "event_type": event_type,
            "description": description,
            "severity": severity,
            "evidence_reference": f"event_timeline.json:event-{len(event_timeline) + 1}",
            "source": "browser",
        })

    def save_artifacts():
        result["duration_seconds"] = round(time.time() - start_time, 2)
        result["redirect_count"] = max(0, len(redirect_chain) - 1)
        result["redirect_chain"] = redirect_chain
        result["network_request_count"] = counters["requests"]
        result["external_network_requests"] = counters["external_requests"]
        result["successful_network_requests"] = counters["successful_requests"]
        result["failed_network_requests"] = counters["failed_requests"]
        result["network_requests_truncated"] = counters["requests"] > len(network_requests)
        (output_dir / "scan_result.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (output_dir / "network.json").write_text(
            json.dumps(network_requests, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (output_dir / "event_timeline.json").write_text(
            json.dumps(event_timeline, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    record_event("navigation_started", f"Browser navigation started for {args.url}")
    browser = None
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage"],
            )
            result["browser_started"] = True
            result["network_capture_available"] = True
            context = browser.new_context(viewport={"width": 1280, "height": 800})
            page = context.new_page()
            timeout_ms = max(1000, args.timeout * 1000)
            page.set_default_timeout(timeout_ms)

            def request_key(request):
                return id(getattr(request, "_impl_obj", request))

            def on_request(request):
                counters["requests"] += 1
                domain = get_domain(request.url)
                is_external = bool(domain and domain != submitted_domain)
                if is_external:
                    counters["external_requests"] += 1
                item = {
                    "id": f"req-{counters['requests']}",
                    "timestamp": get_iso_timestamp(),
                    "url": request.url,
                    "method": request.method,
                    "resource_type": request.resource_type,
                    "domain": domain,
                    "is_external": is_external,
                    "response_status": None,
                    "response_ok": None,
                    "failed": False,
                    "failure": None,
                }
                request_records[request_key(request)] = item
                if len(network_requests) < MAX_STORED_REQUESTS:
                    network_requests.append(item)

            def on_response(response):
                request = response.request
                item = request_records.get(request_key(request))
                if item is not None:
                    item["response_status"] = response.status
                    item["response_ok"] = response.status < 400
                if response.status < 400:
                    counters["successful_requests"] += 1
                else:
                    counters["failed_requests"] += 1

                try:
                    is_main_frame = request.is_navigation_request() and request.frame == page.main_frame
                except Exception:
                    is_main_frame = False
                if is_main_frame and 300 <= response.status < 400:
                    location = response.headers.get("location")
                    if location:
                        destination = urljoin(response.url, location)
                        if destination not in redirect_chain:
                            redirect_chain.append(destination)
                            record_event(
                                "redirect_observed",
                                f"HTTP {response.status} navigation redirect from {response.url} to {destination}",
                                "warning",
                            )

            def on_request_failed(request):
                counters["failed_requests"] += 1
                item = request_records.get(request_key(request))
                if item is not None:
                    item["failed"] = True
                    item["failure"] = request.failure

            page.on("request", on_request)
            page.on("response", on_response)
            page.on("requestfailed", on_request_failed)

            response = None
            try:
                response = page.goto(args.url, timeout=timeout_ms, wait_until="domcontentloaded")
            except PlaywrightTimeoutError as exc:
                result["error"] = f"Navigation timeout after {args.timeout} seconds: {exc}"
                result["failure_reason"] = "NAVIGATION_TIMEOUT"
                record_event("navigation_timeout", result["error"], "warning")
            except Exception as exc:
                result["error"] = f"Navigation failed: {exc}"
                result["failure_reason"] = classify_failure(str(exc))
                record_event("navigation_failed", result["error"], "warning")

            if response is not None:
                result["http_status"] = response.status
                if response.status in (403, 429):
                    result["error"] = f"Website blocked automated navigation with HTTP {response.status}."
                    result["failure_reason"] = "BLOCKED"
                header_names = (
                    "content-security-policy",
                    "strict-transport-security",
                    "x-frame-options",
                    "x-content-type-options",
                    "referrer-policy",
                    "server",
                )
                response_headers = response.headers
                security_headers.update({
                    name: response_headers[name]
                    for name in header_names
                    if name in response_headers
                })

            try:
                page.wait_for_load_state("networkidle", timeout=min(timeout_ms, 2500))
            except PlaywrightTimeoutError:
                capture_warnings.append("Page did not reach network idle before the short post-navigation wait expired.")
            except Exception as exc:
                capture_warnings.append(f"Post-navigation load wait failed: {exc}")

            try:
                if page.url and page.url != "about:blank":
                    result["final_url"] = page.url
                    if page.url not in redirect_chain:
                        redirect_chain.append(page.url)
                if result["http_status"] is None and response is not None:
                    result["http_status"] = response.status
            except Exception as exc:
                capture_warnings.append(f"Could not read the final page URL: {exc}")

            try:
                if page.url and page.url != "about:blank":
                    result["page_title"] = page.title()
                    html = page.content()
                    if html.strip():
                        result["page_content_captured"] = True
                        (output_dir / "page.html").write_text(html, encoding="utf-8", errors="replace")
                        result["html_saved"] = True

                    page_data = page.evaluate("""() => {
                      const absolute = (value) => {
                        try { return new URL(value, document.baseURI).href; } catch { return value || ''; }
                      };
                      const cleanUrl = (value) => {
                        const url = absolute(value);
                        return url.startsWith('data:') ? 'data:[omitted]' : url;
                      };
                      const text = document.body ? document.body.innerText : '';
                      const metadata = {};
                      for (const meta of document.querySelectorAll('meta[name], meta[property]')) {
                        const key = meta.getAttribute('name') || meta.getAttribute('property');
                        if (key && meta.content) metadata[key] = meta.content.slice(0, 1000);
                      }
                      const scripts = Array.from(document.scripts).slice(0, 200).map((script) => {
                        const source = script.textContent || '';
                        return {
                          src: script.src || '',
                          is_inline: !script.src,
                          suspicious_patterns: [
                            /\\beval\\s*\\(/i.test(source) && 'eval',
                            /\\bnew\\s+Function\\s*\\(/i.test(source) && 'Function constructor',
                            /\\batob\\s*\\(/i.test(source) && 'base64 decode',
                            /document\\.write\\s*\\(/i.test(source) && 'document.write',
                            /(window\\.)?location\\.(href|replace|assign)/i.test(source) && 'script redirect'
                          ].filter(Boolean)
                        };
                      });
                      const forms = Array.from(document.forms).slice(0, 100).map((form, index) => {
                        const action = absolute(form.getAttribute('action') || location.href);
                        const fields = Array.from(form.querySelectorAll('input,select,textarea')).map((field) => ({
                          type: (field.getAttribute('type') || field.tagName.toLowerCase()).toLowerCase(),
                          name: field.getAttribute('name') || '',
                          id: field.id || ''
                        }));
                        return { form_index: index + 1, action, method: (form.method || 'GET').toUpperCase(), fields };
                      });
                      return {
                        page_text: text.slice(0, 20000),
                        metadata,
                        links: Array.from(document.querySelectorAll('a[href]')).slice(0, 200).map((link) => ({
                          url: cleanUrl(link.href),
                          text: (link.innerText || link.getAttribute('aria-label') || '').trim().slice(0, 300)
                        })),
                        forms,
                        scripts,
                        images: Array.from(document.images).slice(0, 200).map((image) => ({
                          src: cleanUrl(image.currentSrc || image.src),
                          alt: (image.alt || '').slice(0, 300)
                        })),
                        iframes: Array.from(document.querySelectorAll('iframe')).slice(0, 100).map((frame) => ({
                          src: cleanUrl(frame.src),
                          title: frame.title || ''
                        })),
                        storage_keys: {
                          local_storage: (() => { try { return Object.keys(localStorage); } catch { return []; } })(),
                          session_storage: (() => { try { return Object.keys(sessionStorage); } catch { return []; } })()
                        }
                      };
                    }""")
                    result["page_text"] = page_data["page_text"]
                    result["page_metadata"] = page_data["metadata"]
                    result["links"] = page_data["links"]
                    result["forms_detail"] = page_data["forms"]
                    result["scripts_detail"] = page_data["scripts"]
                    result["images_detail"] = page_data["images"]
                    result["iframes_detail"] = page_data["iframes"]
                    result["storage_keys"] = page_data["storage_keys"]

                    final_domain = get_domain(result["final_url"])
                    for form in result["forms_detail"]:
                        action_domain = get_domain(form["action"])
                        form["is_external"] = bool(action_domain and action_domain != final_domain)
                        form["has_password"] = any(
                            field["type"] == "password" or "pass" in field["name"].lower()
                            for field in form["fields"]
                        )
                        form["has_payment"] = any(
                            any(token in (field["name"] + field["id"]).lower() for token in ("card", "cvv", "cvc", "payment", "expiry"))
                            for field in form["fields"]
                        )

                    result["forms_detected"] = len(result["forms_detail"])
                    result["external_forms"] = sum(1 for form in result["forms_detail"] if form["is_external"])
                    result["password_fields"] = sum(
                        1 for form in result["forms_detail"] for field in form["fields"]
                        if field["type"] == "password" or "pass" in field["name"].lower()
                    )
                    result["payment_fields"] = sum(
                        1 for form in result["forms_detail"] for field in form["fields"]
                        if any(token in (field["name"] + field["id"]).lower() for token in ("card", "cvv", "cvc", "payment", "expiry"))
                    )
                    result["scripts_detected"] = len(result["scripts_detail"])
                    record_event("dom_captured", f"Captured title '{result['page_title']}', {result['forms_detected']} forms, and {len(result['links'])} links.")
            except Exception as exc:
                capture_warnings.append(f"Page DOM extraction failed: {exc}")

            try:
                cookies = context.cookies()
                result["cookies_detail"] = [
                    {
                        "name": item.get("name", ""),
                        "domain": item.get("domain", ""),
                        "secure": item.get("secure", False),
                        "http_only": item.get("httpOnly", False),
                        "same_site": item.get("sameSite", ""),
                    }
                    for item in cookies
                ]
                result["cookies_count"] = len(result["cookies_detail"])
            except Exception as exc:
                capture_warnings.append(f"Cookie metadata extraction failed: {exc}")

            screenshot_path = output_dir / "screenshot.png"
            try:
                page.screenshot(path=str(screenshot_path), full_page=True, timeout=max(6000, timeout_ms))
                result["screenshot_saved"] = screenshot_path.is_file() and screenshot_path.stat().st_size > 0
            except Exception as exc:
                result["screenshot_error"] = str(exc)
                try:
                    page.screenshot(path=str(screenshot_path), full_page=False, timeout=max(6000, timeout_ms))
                    result["screenshot_saved"] = screenshot_path.is_file() and screenshot_path.stat().st_size > 0
                except Exception as fallback_exc:
                    result["screenshot_error"] = f"{exc}; viewport retry failed: {fallback_exc}"
                    if screenshot_path.exists():
                        screenshot_path.unlink()
            if result["screenshot_saved"]:
                behavioral_actions.append(f"Captured rendered page screenshot ({screenshot_path.stat().st_size} bytes).")
            else:
                capture_warnings.append("No actual browser screenshot could be captured.")

            if result["page_content_captured"]:
                behavioral_actions.append(f"Captured page DOM and title: {result['page_title'] or '(empty title)'}")
            if result["http_status"] is not None:
                behavioral_actions.append(f"Main document returned HTTP {result['http_status']}.")
            if counters["requests"] == 0:
                capture_warnings.append("Playwright emitted no network request events.")

            context.close()

    except Exception as exc:
        if not result["error"]:
            result["error"] = f"Playwright sandbox failed: {exc}"
        result["failure_reason"] = classify_failure(result["error"], result["http_status"])
        record_event("sandbox_failure", result["error"], "error")
    finally:
        if browser:
            try:
                browser.close()
            except Exception:
                pass

    if result["error"] and not result["failure_reason"]:
        result["failure_reason"] = classify_failure(result["error"], result["http_status"])
    if not result["browser_started"]:
        result["status"] = "FAILED"
    elif result["page_content_captured"] and result["screenshot_saved"] and not result["error"]:
        result["status"] = "SUCCESS"
    else:
        result["status"] = "PARTIAL"
    result["executed"] = result["browser_started"]
    result["external_domains"] = sorted({
        item["domain"] for item in network_requests
        if item.get("is_external") and item.get("domain")
    })
    result["scripts_with_suspicious_patterns"] = [
        item for item in result["scripts_detail"] if item.get("suspicious_patterns")
    ]
    record_event("sandbox_completed", f"Capture ended with status {result['status']}.")
    save_artifacts()

    print(json.dumps({
        "status": result["status"],
        "duration_seconds": result["duration_seconds"],
        "final_url": result["final_url"],
        "page_title": result["page_title"],
        "screenshot_saved": result["screenshot_saved"],
        "network_requests": result["network_request_count"],
        "error": result["error"],
    }))


if __name__ == "__main__":
    main()
