import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

from app.config import (
    RUNNER_DIR,
    SANDBOX_CPU_LIMIT,
    SANDBOX_DOCKER_IMAGE,
    SANDBOX_MEMORY_LIMIT,
    SANDBOX_TIMEOUT_SECONDS,
)
from app.models.schemas import SandboxResult
from app.services.evidence import get_scan_dir
from app.utils.logger import logger

RUNNER_SCRIPT = RUNNER_DIR / "run_sandbox.py"
CAPTURE_FILES = (
    "screenshot.png",
    "page.html",
    "scan_result.json",
    "network.json",
    "event_timeline.json",
)

_docker_available_cache = None
_docker_last_check = 0.0


def _clear_capture_files(raw_dir: Path) -> None:
    for filename in CAPTURE_FILES:
        old_file = raw_dir / filename
        if old_file.exists():
            old_file.unlink()


def is_docker_available() -> bool:
    """Check whether Docker is installed and the daemon responds."""
    global _docker_available_cache, _docker_last_check
    now = time.time()
    if _docker_available_cache is not None and (now - _docker_last_check) < 60.0:
        return _docker_available_cache
    if not shutil.which("docker"):
        _docker_available_cache = False
        _docker_last_check = now
        return False
    try:
        response = subprocess.run(["docker", "info"], capture_output=True, timeout=2)
        _docker_available_cache = response.returncode == 0
    except (OSError, subprocess.SubprocessError):
        _docker_available_cache = False
    _docker_last_check = now
    return _docker_available_cache


def execute_dynamic_sandbox(scan_id: str, target_url: str) -> SandboxResult:
    """Run Playwright in Docker when available, otherwise use the local browser."""
    raw_dir = get_scan_dir(scan_id) / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    _clear_capture_files(raw_dir)

    start_time = time.time()
    engine_name = "local_playwright"
    runner_error: Optional[str] = None

    if is_docker_available():
        engine_name = "docker_sandbox"
        command = [
            "docker", "run", "--rm",
            f"--name=sentinelnet-{scan_id.lower()}",
            f"--memory={SANDBOX_MEMORY_LIMIT}",
            f"--cpus={SANDBOX_CPU_LIMIT}",
            "-v", f"{raw_dir.resolve()}:/output",
            "-v", f"{RUNNER_DIR.resolve()}:/app/runner",
            "--entrypoint", "python",
            SANDBOX_DOCKER_IMAGE,
            "/app/runner/run_sandbox.py",
            "--url", target_url,
            "--output-dir", "/output",
            "--timeout", str(SANDBOX_TIMEOUT_SECONDS),
        ]
        try:
            process = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=SANDBOX_TIMEOUT_SECONDS + 15,
            )
            if process.returncode == 0 and (raw_dir / "scan_result.json").exists():
                logger.info(f"[{scan_id}] Docker Playwright capture completed.")
            else:
                runner_error = (
                    f"Docker runner exited with code {process.returncode}: "
                    f"{(process.stderr or process.stdout or 'no diagnostic output').strip()[:1000]}"
                )
                logger.warning(f"[{scan_id}] {runner_error}; retrying with local Playwright.")
                engine_name = "local_playwright_fallback"
                _clear_capture_files(raw_dir)
                runner_error = _run_local_playwright(scan_id, target_url, raw_dir) or runner_error
        except subprocess.TimeoutExpired as exc:
            runner_error = f"Docker sandbox exceeded {SANDBOX_TIMEOUT_SECONDS + 15}s: {exc}"
            logger.warning(f"[{scan_id}] {runner_error}; retrying with local Playwright.")
            engine_name = "local_playwright_fallback"
            _clear_capture_files(raw_dir)
            runner_error = _run_local_playwright(scan_id, target_url, raw_dir) or runner_error
        except OSError as exc:
            runner_error = f"Docker invocation failed: {exc}"
            logger.warning(f"[{scan_id}] {runner_error}; retrying with local Playwright.")
            engine_name = "local_playwright_fallback"
            _clear_capture_files(raw_dir)
            runner_error = _run_local_playwright(scan_id, target_url, raw_dir) or runner_error
    else:
        logger.info(f"[{scan_id}] Docker unavailable; using local Playwright.")
        runner_error = _run_local_playwright(scan_id, target_url, raw_dir)

    duration = round(time.time() - start_time, 2)
    result_path = raw_dir / "scan_result.json"
    if not result_path.is_file():
        reason = runner_error or "Playwright did not write scan_result.json."
        logger.error(f"[{scan_id}] Dynamic sandbox produced no result: {reason}")
        return SandboxResult(
            executed=False,
            status="FAILED",
            failure_reason="INFRASTRUCTURE",
            execution_engine=engine_name,
            duration_seconds=duration,
            error=reason,
        )

    try:
        data: Dict[str, Any] = json.loads(result_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        reason = f"Could not read sandbox result JSON: {exc}"
        logger.exception(f"[{scan_id}] {reason}")
        return SandboxResult(
            executed=False,
            status="FAILED",
            failure_reason="INFRASTRUCTURE",
            execution_engine=engine_name,
            duration_seconds=duration,
            error=reason,
        )

    if runner_error and data.get("status") == "SUCCESS":
        data.setdefault("capture_warnings", []).append(f"Container fallback used: {runner_error}")

    captured_requests = []
    network_path = raw_dir / "network.json"
    if network_path.is_file():
        try:
            network_data = json.loads(network_path.read_text(encoding="utf-8"))
            if isinstance(network_data, list):
                captured_requests = network_data[:MAX_NETWORK_ROWS]
            else:
                logger.error(f"[{scan_id}] network.json was not a JSON list.")
        except (OSError, json.JSONDecodeError) as exc:
            logger.error(f"[{scan_id}] Could not read network telemetry: {exc}")
            data.setdefault("capture_warnings", []).append(f"Network telemetry file could not be read: {exc}")
    elif data.get("network_capture_available"):
        data.setdefault("capture_warnings", []).append("Playwright reported network capture, but network.json is missing.")

    screenshot_path = raw_dir / "screenshot.png"
    html_path = raw_dir / "page.html"
    screenshot_file = "screenshot.png" if screenshot_path.is_file() and screenshot_path.stat().st_size > 0 else None
    html_file = "page.html" if html_path.is_file() and html_path.stat().st_size > 0 else None

    return SandboxResult(
        executed=bool(data.get("executed", data.get("browser_started", False))),
        status=data.get("status", "PARTIAL"),
        failure_reason=data.get("failure_reason"),
        browser_started=bool(data.get("browser_started", False)),
        page_content_captured=bool(data.get("page_content_captured", False)),
        network_capture_available=bool(data.get("network_capture_available", False)),
        execution_engine=engine_name,
        duration_seconds=duration,
        final_url=data.get("final_url", ""),
        page_title=data.get("page_title", ""),
        http_status=data.get("http_status"),
        page_text=data.get("page_text", ""),
        page_metadata=data.get("page_metadata", {}),
        links=data.get("links", []),
        scripts_detail=data.get("scripts_detail", []),
        scripts_with_suspicious_patterns=data.get("scripts_with_suspicious_patterns", []),
        images_detail=data.get("images_detail", []),
        iframes_detail=data.get("iframes_detail", []),
        storage_keys=data.get("storage_keys", {}),
        cookies_detail=data.get("cookies_detail", []),
        capture_warnings=data.get("capture_warnings", []),
        network_requests_truncated=bool(data.get("network_requests_truncated", False)),
        redirect_count=int(data.get("redirect_count", 0)),
        redirect_chain=data.get("redirect_chain", []),
        network_request_count=int(data.get("network_request_count", len(captured_requests))),
        external_network_requests=int(data.get("external_network_requests", 0)),
        successful_network_requests=int(data.get("successful_network_requests", 0)),
        failed_network_requests=int(data.get("failed_network_requests", 0)),
        forms_detected=int(data.get("forms_detected", 0)),
        external_forms=int(data.get("external_forms", 0)),
        password_fields=int(data.get("password_fields", 0)),
        payment_fields=int(data.get("payment_fields", 0)),
        scripts_detected=int(data.get("scripts_detected", len(data.get("scripts_detail", [])))),
        external_domains=data.get("external_domains", []),
        screenshot_file=screenshot_file,
        html_file=html_file,
        cookies_count=int(data.get("cookies_count", 0)),
        security_headers=data.get("security_headers", {}),
        behavioral_actions=data.get("behavioral_actions", []),
        network_requests=captured_requests,
        forms_detail=data.get("forms_detail", []),
        error=data.get("error") or (runner_error if data.get("status") != "SUCCESS" else None),
    )


MAX_NETWORK_ROWS = 500


def _run_local_playwright(scan_id: str, target_url: str, output_dir: Path) -> Optional[str]:
    timeout_sec = max(SANDBOX_TIMEOUT_SECONDS, 18)
    command = [
        sys.executable,
        str(RUNNER_SCRIPT),
        "--url", target_url,
        "--output-dir", str(output_dir),
        "--timeout", str(timeout_sec),
    ]
    try:
        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout_sec + 5,
        )
    except subprocess.TimeoutExpired as exc:
        reason = f"Local Playwright runner exceeded {timeout_sec + 5}s: {exc}"
        logger.error(f"[{scan_id}] {reason}")
        return reason
    except OSError as exc:
        reason = f"Could not start local Playwright runner: {exc}"
        logger.exception(f"[{scan_id}] {reason}")
        return reason

    if process.returncode != 0:
        reason = (
            f"Local Playwright runner exited with code {process.returncode}: "
            f"{(process.stderr or process.stdout or 'no diagnostic output').strip()[:1000]}"
        )
        logger.error(f"[{scan_id}] {reason}")
        return reason
    return None
