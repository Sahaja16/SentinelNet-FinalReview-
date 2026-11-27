"""
SentinelNet — Intelligent URL Cache Normalizer and Key Generator

Implements safe, canonical URL normalization adhering to RFC 3986 while avoiding
unsafe collapses that would conflate distinct resources.

Rules:
1. Scheme normalization: Lowercased; only http and https are valid.
2. Hostname normalization: Lowercased, stripped of trailing dots (FQDN), IDN punycode handling.
3. Port normalization: Default ports (80 for http, 443 for https) stripped; non-default ports preserved.
4. Path normalization: Empty root path normalized to '/'; dot segments ('.' and '..') resolved;
   non-root trailing slashes preserved to prevent conflating distinct server endpoints.
5. Query parameter normalization: All query parameters preserved (never dropped);
   parameters sorted deterministically by key and value to prevent ordering differences from missing cache.
6. Fragment normalization: Standard anchor fragments (e.g., #top, #section) are removed since they do
   not affect HTTP requests; client-side routing fragments (e.g., #!/login or #/route) are preserved.
7. Safe validation: Malformed or unparseable URLs raise ValueError safely without crashes.
8. Cache Key: Cryptographic SHA-256 digest of the canonical normalized URL string.
"""
import re
import posixpath
import hashlib
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode
from typing import Tuple, NamedTuple, Optional
from app.utils.logger import logger

ALLOWED_SCHEMES = {"http", "https"}

class NormalizedURLResult(NamedTuple):
    normalized_url: str
    url_hash: str
    original_url: str

def is_routing_fragment(fragment: str) -> bool:
    """
    Determines whether a URL fragment is significant for client-side routing
    (e.g., SPA routing like #!/login or #/dashboard or query fragments like #access_token=...)
    versus a plain document anchor (#top, #header, #section1).
    """
    if not fragment:
        return False
    frag = fragment.strip()
    if frag.startswith("!") or frag.startswith("/"):
        return True
    if "=" in frag or "&" in frag or "?" in frag:
        return True
    return False

def normalize_path(path: str) -> str:
    """
    Normalizes URL path safely:
    - Empty path is normalized to '/' for root HTTP/HTTPS URLs.
    - Resolves relative dot segments ('.' and '..') while preserving leading/trailing slashes.
    - Preserves whether a non-root path had a trailing slash.
    """
    if not path or path == "/":
        return "/"

    had_trailing_slash = path.endswith("/")
    had_leading_slash = path.startswith("/")

    # Normalize dot segments using posixpath
    normalized = posixpath.normpath(path)

    # Ensure leading slash is maintained
    if had_leading_slash and not normalized.startswith("/"):
        normalized = "/" + normalized

    # Preserve trailing slash for non-root directories if original had it
    if had_trailing_slash and not normalized.endswith("/") and normalized != "/":
        normalized = normalized + "/"

    return normalized

def normalize_url(raw_url: str) -> NormalizedURLResult:
    """
    Normalizes a raw target URL into canonical representation for reputation caching
    and computes its SHA-256 hash.

    Raises:
        ValueError: If raw_url is empty, malformed, or specifies an unsupported scheme.
    """
    if not raw_url or not isinstance(raw_url, str):
        raise ValueError("URL cannot be empty or non-string.")

    cleaned = raw_url.strip()
    if not cleaned:
        raise ValueError("URL cannot be empty whitespace.")

    # Match scheme
    scheme_match = re.match(r"^([a-zA-Z][a-zA-Z0-9+\-.]*):", cleaned)
    if scheme_match:
        detected_scheme = scheme_match.group(1).lower()
        if detected_scheme not in ALLOWED_SCHEMES:
            raise ValueError(f"Unsupported URL scheme '{detected_scheme}'. Cache only supports HTTP and HTTPS.")
    else:
        # Default to http:// if scheme was omitted
        cleaned = f"http://{cleaned}"

    try:
        parsed = urlparse(cleaned)
    except Exception as e:
        raise ValueError(f"Malformed URL cannot be parsed: {e}")

    scheme = parsed.scheme.lower()
    if scheme not in ALLOWED_SCHEMES:
        raise ValueError(f"Unsupported protocol '{scheme}'.")

    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        raise ValueError("URL must include a valid hostname.")

    # Remove trailing dot from FQDN (e.g. 'example.com.' -> 'example.com')
    if hostname.endswith("."):
        hostname = hostname[:-1]

    if not hostname:
        raise ValueError("Hostname cannot be empty after stripping trailing FQDN dot.")

    # Handle Punycode / IDN encoding safely
    try:
        hostname = hostname.encode("idna").decode("ascii")
    except Exception:
        # If IDNA encoding fails, keep lowercased ascii/raw hostname
        pass

    # Basic hostname syntax check (reject invalid characters or spaces)
    if any(c in hostname for c in " \t\r\n\\\"'<>{}`"):
        raise ValueError(f"Invalid characters detected in hostname '{hostname}'.")

    # Handle default ports
    port = parsed.port
    if port is not None:
        if port < 1 or port > 65535:
            raise ValueError(f"Invalid port number: {port}")
        # Strip default port 80 for http, 443 for https
        if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
            port = None

    # Construct normalized netloc
    if port:
        netloc = f"{hostname}:{port}"
    else:
        netloc = hostname

    # Path normalization
    raw_path = parsed.path or ""
    path = normalize_path(raw_path)

    # Query normalization: preserve all parameters, sort deterministically
    raw_query = parsed.query or ""
    if raw_query:
        params = parse_qsl(raw_query, keep_blank_values=True)
        # Sort params by key, then value for deterministic cache key
        sorted_params = sorted(params, key=lambda kv: (kv[0], kv[1]))
        normalized_query = urlencode(sorted_params, doseq=True)
    else:
        normalized_query = ""

    # Fragment handling: strip standard document anchor fragments, preserve routing fragments
    raw_fragment = parsed.fragment or ""
    if is_routing_fragment(raw_fragment):
        fragment = raw_fragment.strip()
    else:
        fragment = ""

    # Reconstruct canonical URL
    normalized_url = urlunparse((
        scheme,
        netloc,
        path,
        "",  # params (rarely used, merged with path)
        normalized_query,
        fragment
    ))

    # Compute SHA-256
    url_hash = hashlib.sha256(normalized_url.encode("utf-8")).hexdigest()

    return NormalizedURLResult(
        normalized_url=normalized_url,
        url_hash=url_hash,
        original_url=raw_url.strip()
    )

def compute_url_hash(normalized_url: str) -> str:
    """Computes SHA-256 hash of a normalized URL string."""
    return hashlib.sha256(normalized_url.encode("utf-8")).hexdigest()
