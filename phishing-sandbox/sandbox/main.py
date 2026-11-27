import sys
import json
import uuid
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright


# ============================================================
# INPUT
# ============================================================

if len(sys.argv) < 2:
    print("Usage: python main.py <URL>")
    sys.exit(1)

submitted_url = sys.argv[1]


# ============================================================
# EVIDENCE DIRECTORY
# ============================================================

EVIDENCE_ROOT = Path("/app/evidence")

timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
unique_id = uuid.uuid4().hex[:8]

scan_id = f"scan_{timestamp}_{unique_id}"

SCAN_DIR = EVIDENCE_ROOT / scan_id
DOWNLOAD_DIR = SCAN_DIR / "downloads"

SCAN_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# FORENSIC TIMELINE
# ============================================================

event_timeline = []


def current_timestamp():
    return datetime.now(timezone.utc).isoformat()


def add_event(event_name, details=None):
    event = {
        "timestamp": current_timestamp(),
        "event": event_name
    }

    if details is not None:
        event["details"] = details

    event_timeline.append(event)


# ============================================================
# HELPERS
# ============================================================

def get_domain(url):
    try:
        return urlparse(url).netloc.lower()
    except Exception:
        return ""


def is_external(url, base_domain):
    domain = get_domain(url)

    if not domain:
        return False

    return domain != base_domain


# ============================================================
# START TIMELINE
# ============================================================

add_event(
    "scan_started",
    {
        "scan_id": scan_id,
        "url": submitted_url
    }
)


# ============================================================
# MAIN SANDBOX
# ============================================================

with sync_playwright() as p:

    browser = None

    try:

        # ----------------------------------------------------
        # START BROWSER
        # ----------------------------------------------------

        add_event(
            "browser_starting",
            {
                "browser": "chromium",
                "headless": True
            }
        )

        browser = p.chromium.launch(
            headless=True
        )

        add_event(
            "browser_started",
            {
                "browser": "chromium"
            }
        )

        page = browser.new_page(
            accept_downloads=True
        )

        network_requests = []
        downloads = []

        # ----------------------------------------------------
        # NETWORK CAPTURE
        # ----------------------------------------------------

        def record_request(request):

            try:

                network_requests.append({
                    "timestamp": current_timestamp(),
                    "url": request.url,
                    "method": request.method,
                    "resource_type": request.resource_type,
                    "domain": get_domain(request.url)
                })

            except Exception:
                pass

        page.on(
            "request",
            record_request
        )

        # ----------------------------------------------------
        # DOWNLOAD CAPTURE
        # ----------------------------------------------------

        def record_download(download):

            try:

                suggested_name = download.suggested_filename

                destination = DOWNLOAD_DIR / suggested_name

                download.save_as(
                    str(destination)
                )

                downloads.append({
                    "timestamp": current_timestamp(),
                    "filename": suggested_name,
                    "path": str(
                        destination.relative_to(SCAN_DIR)
                    ),
                    "url": download.url
                })

                add_event(
                    "download_detected",
                    {
                        "filename": suggested_name,
                        "url": download.url
                    }
                )

            except Exception as e:

                downloads.append({
                    "timestamp": current_timestamp(),
                    "error": str(e)
                })

        page.on(
            "download",
            record_download
        )

        # ====================================================
        # NAVIGATION
        # ====================================================

        redirect_count = 0
        redirect_chain = []

        add_event(
            "navigation_started",
            {
                "url": submitted_url
            }
        )

        response = page.goto(
            submitted_url,
            wait_until="domcontentloaded",
            timeout=30000
        )
        # ----------------------------------------------------
        # REDIRECT CHAIN
        # ----------------------------------------------------

        current_request = response.request if response else None

        redirect_requests = []

        while current_request:

            redirect_requests.append(
                current_request.url
            )

            current_request = (
                current_request.redirected_from
            )

        # Final -> original, so reverse it.
        redirect_chain = list(
            reversed(redirect_requests)
        )

        redirect_count = max(
            len(redirect_chain) - 1,
            0
        )

        # Record each redirect as a forensic event.
        for index in range(
            1,
            len(redirect_chain)
        ):

            add_event(
                "redirect",
                {
                    "from": redirect_chain[index - 1],
                    "to": redirect_chain[index]
                }
            )

        # ----------------------------------------------------
        # NAVIGATION COMPLETED
        # ----------------------------------------------------

        final_url = page.url

        add_event(
            "navigation_completed",
            {
                "submitted_url": submitted_url,
                "final_url": final_url,
                "redirect_count": redirect_count
            }
        )

        # ----------------------------------------------------
        # BASIC PAGE INFORMATION
        # ----------------------------------------------------

        page_title = page.title()

        final_domain = get_domain(
            final_url
        )

        submitted_domain = get_domain(
            submitted_url
        )

        add_event(
            "page_loaded",
            {
                "url": final_url,
                "title": page_title,
                "domain": final_domain
            }
        )

        # ====================================================
        # SAVE SCREENSHOT
        # ====================================================

        screenshot_path = (
            SCAN_DIR / "screenshot.png"
        )

        page.screenshot(
            path=str(screenshot_path),
            full_page=True
        )

        add_event(
            "screenshot_created",
            {
                "file": "screenshot.png"
            }
        )

        # ====================================================
        # SAVE HTML
        # ====================================================

        html_path = (
            SCAN_DIR / "page.html"
        )

        # ============================================================
        # HTML CAPTURE
        # ============================================================

        html = None

        for attempt in range(3):

            try:
                # Give dynamically navigating pages a moment to settle.
                page.wait_for_load_state(
                    "domcontentloaded",
                    timeout=10000
                )

                html = page.content()

                break

            except Exception as e:
                print(f"HTML capture attempt {attempt + 1} failed: {e}")

                if attempt < 2:
                    page.wait_for_timeout(2000)

        if html is None:

            # Last-resort DOM capture.
            try:

                html = page.locator(
                    "html"
                ).evaluate(
                    "(element) => element.outerHTML"
                )

            except Exception as e:

                print("HTML capture failed completely:",e)

                html = ""

        html_path.write_text(
            html,
            encoding="utf-8"
        )

        print("HTML saved.")

        add_event(
            "html_saved",
            {
                "file": "page.html"
            }
        )

        # ====================================================
        # LINKS
        # ====================================================

        links = page.locator(
            "a"
        ).evaluate_all(
            """
            elements => elements
                .map(a => a.href)
                .filter(href => href)
            """
        )

        external_links = [
            link
            for link in links
            if is_external(
                link,
                submitted_domain
            )
        ]

        add_event(
            "links_analyzed",
            {
                "total_links": len(links),
                "external_links": len(
                    external_links
                )
            }
        )

        # ====================================================
        # FORMS
        # ====================================================

        forms = page.locator(
            "form"
        ).evaluate_all(
            """
            forms => forms.map(form => ({
                action: form.action,
                method: form.method
            }))
            """
        )

        external_forms = [
            form
            for form in forms
            if is_external(
                form["action"],
                submitted_domain
            )
        ]

        add_event(
            "forms_analyzed",
            {
                "total_forms": len(forms),
                "external_forms": len(
                    external_forms
                )
            }
        )

        # ====================================================
        # FORM FIELDS
        # ====================================================

        password_fields = page.locator(
            'input[type="password"]'
        ).count()

        email_fields = page.locator(
            'input[type="email"]'
        ).count()

        username_fields = page.locator(
            'input[name*="user" i], '
            'input[name*="login" i], '
            'input[name*="username" i]'
        ).count()

        payment_fields = page.locator(
            'input[name*="card" i], '
            'input[name*="cvv" i], '
            'input[name*="payment" i], '
            'input[name*="expiry" i]'
        ).count()

        login_related_fields = page.locator(
            'input[name*="login" i], '
            'input[name*="password" i], '
            'input[type="password"]'
        ).count()

        add_event(
            "form_fields_analyzed",
            {
                "password_fields": password_fields,
                "email_fields": email_fields,
                "username_fields": username_fields,
                "payment_fields": payment_fields,
                "login_related_fields":
                    login_related_fields
            }
        )

        # ====================================================
        # SCRIPTS
        # ====================================================

        scripts = page.locator(
            "script"
        ).evaluate_all(
            """
            scripts => scripts
                .map(script => script.src)
                .filter(src => src)
            """
        )

        external_scripts = [
            script
            for script in scripts
            if is_external(
                script,
                submitted_domain
            )
        ]

        add_event(
            "scripts_analyzed",
            {
                "total_scripts": len(scripts),
                "external_scripts": len(
                    external_scripts
                )
            }
        )

        # ====================================================
        # PAGE TEXT
        # ====================================================

        page_text = page.locator(
            "body"
        ).inner_text()

        urgency_words = [
            "urgent",
            "immediately",
            "verify",
            "suspended",
            "expire",
            "warning",
            "action required"
        ]

        credential_words = [
            "password",
            "username",
            "login",
            "sign in",
            "credential",
            "verify account"
        ]

        urgency_count = sum(
            page_text.lower().count(word)
            for word in urgency_words
        )

        credential_count = sum(
            page_text.lower().count(word)
            for word in credential_words
        )

        add_event(
            "page_text_analyzed",
            {
                "page_text_length": len(
                    page_text
                ),
                "urgency_word_count":
                    urgency_count,
                "credential_word_count":
                    credential_count
            }
        )

        # ====================================================
        # NETWORK DOMAINS
        # ====================================================

        network_domains = set()

        for request in network_requests:

            domain = get_domain(
                request["url"]
            )

            if domain:
                network_domains.add(
                    domain
                )

        external_network_domains = [
            domain
            for domain in network_domains
            if domain != submitted_domain
        ]

        add_event(
            "network_analysis_completed",
            {
                "total_requests":
                    len(network_requests),
                "unique_domains":
                    len(network_domains),
                "external_domains":
                    len(external_network_domains)
            }
        )

        # ====================================================
        # DOWNLOAD ANALYSIS
        # ====================================================

        add_event(
            "download_analysis_completed",
            {
                "download_count":
                    len(downloads)
            }
        )

        # ====================================================
        # SCAN COMPLETED EVENT
        # ====================================================

        add_event(
            "scan_completed",
            {
                "scan_id": scan_id,
                "final_url": final_url
            }
        )

        # ====================================================
        # RESULT
        # ====================================================

        result = {

            # ------------------------------------------------
            # IDENTIFICATION
            # ------------------------------------------------

            "scan_id": scan_id,

            "scan_started_at": timestamp,

            "scan_completed_at":
                current_timestamp(),

            "submitted_url":
                submitted_url,

            # ------------------------------------------------
            # PAGE
            # ------------------------------------------------

            "final_url":
                final_url,

            "page_title":
                page_title,

            "url_length":
                len(submitted_url),

            "uses_https":
                submitted_url.lower().startswith(
                    "https://"
                ),

            # ------------------------------------------------
            # REDIRECTS
            # ------------------------------------------------

            "redirect_count":
                redirect_count,

            "redirect_chain":
                redirect_chain,

            "final_domain":
                final_domain,

            "final_domain_changed":
                final_domain != submitted_domain,

            # ------------------------------------------------
            # LINKS
            # ------------------------------------------------

            "total_links":
                len(links),

            "external_links":
                len(external_links),

            "external_link_ratio":
                (
                    len(external_links)
                    / len(links)
                    if links
                    else 0
                ),

            # ------------------------------------------------
            # FORMS
            # ------------------------------------------------

            "total_forms":
                len(forms),

            "external_forms":
                len(external_forms),

            # ------------------------------------------------
            # FORM FIELDS
            # ------------------------------------------------

            "password_fields":
                password_fields,

            "email_fields":
                email_fields,

            "username_fields":
                username_fields,

            "payment_fields":
                payment_fields,

            "login_related_fields":
                login_related_fields,

            # ------------------------------------------------
            # SCRIPTS
            # ------------------------------------------------

            "total_scripts":
                len(scripts),

            "external_scripts":
                len(external_scripts),

            # ------------------------------------------------
            # NETWORK
            # ------------------------------------------------

            "total_network_requests":
                len(network_requests),

            "unique_network_domains":
                len(network_domains),

            "external_network_domains":
                len(external_network_domains),

            # ------------------------------------------------
            # DOWNLOADS
            # ------------------------------------------------

            "download_count":
                len(downloads),

            "downloads":
                downloads,

            # ------------------------------------------------
            # TEXT ANALYSIS
            # ------------------------------------------------

            "page_text_length":
                len(page_text),

            "urgency_word_count":
                urgency_count,

            "credential_word_count":
                credential_count,

            # =================================================
            # FORENSIC EVENT TIMELINE
            # =================================================

            "event_timeline":
                event_timeline,

            # =================================================
            # EVIDENCE
            # =================================================

            "evidence": {

                "scan_directory":
                    scan_id,

                "screenshot":
                    "screenshot.png",

                "page_html":
                    "page.html",

                "network_log":
                    "network.json",

                "event_timeline":
                    "event_timeline.json",

                "downloads_directory":
                    "downloads/"
            }
        }

        # ====================================================
        # SAVE scan_result.json
        # ====================================================

        result_path = (
            SCAN_DIR / "scan_result.json"
        )

        result_path.write_text(
            json.dumps(
                result,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        # ====================================================
        # SAVE network.json
        # ====================================================

        network_path = (
            SCAN_DIR / "network.json"
        )

        network_path.write_text(
            json.dumps(
                network_requests,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )
        # ====================================================
        # SAVE event_timeline.json
        # ====================================================

        timeline_path = (
            SCAN_DIR / "event_timeline.json"
        )

        timeline_path.write_text(
            json.dumps(
            event_timeline,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
        )

        # ====================================================
        # OUTPUT
        # ====================================================

        print(
            "\n========== SANDBOX EVIDENCE =========="
        )

        print(
            "Scan ID:",
            scan_id
        )

        print(
            "Submitted URL:",
            submitted_url
        )

        print(
            "Final URL:",
            final_url
        )

        print(
            "Page title:",
            page_title
        )

        print(
            "Redirect count:",
            redirect_count
        )

        print(
            "Total links:",
            len(links)
        )

        print(
            "External links:",
            len(external_links)
        )

        print(
            "Total forms:",
            len(forms)
        )

        print(
            "Password fields:",
            password_fields
        )

        print(
            "Total scripts:",
            len(scripts)
        )

        print(
            "Network requests:",
            len(network_requests)
        )

        print(
            "Downloads:",
            len(downloads)
        )

        print(
            "Timeline events:",
            len(event_timeline)
        )

        print(
            "\nEvidence directory:"
        )

        print(
            SCAN_DIR
        )

        print(
            "\nFiles created:"
        )

        print(
            " - scan_result.json"
        )

        print(
            " - network.json"
        )
        print(
            " - event_timeline.json"
        )
        print(
            " - screenshot.png"
        )

        print(
            " - page.html"
        )

        print(
            " - downloads/"
        )

        print(
            " - event_timeline.json"
        )

    except Exception as e:

        # ====================================================
        # ERROR EVIDENCE
        # ====================================================

        add_event(
            "scan_failed",
            {
                "error": str(e)
            }
        )

        error_result = {

            "scan_id":
                scan_id,

            "submitted_url":
                submitted_url,

            "error":
                str(e),

            "timestamp":
                timestamp,

            "event_timeline":
                event_timeline
        }

        error_path = (
            SCAN_DIR / "error.json"
        )

        error_path.write_text(
            json.dumps(
                error_result,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        print(
            "Sandbox error:",
            e
        )

        raise

    finally:

        if browser is not None:
            browser.close()