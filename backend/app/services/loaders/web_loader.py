import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from app.config import get_settings

MAX_DOWNLOAD_BYTES = 2 * 1024 * 1024  # 2 MB
MAX_REDIRECTS = 3


def validate_safe_url(url: str) -> str:
    """
    Validate URL scheme and resolved IP addresses to prevent SSRF.
    Blocks non-HTTP(S), localhost, private, link-local, and cloud metadata IPs.
    """
    parsed = urlparse((url or "").strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only http and https URLs are allowed.")
    if not parsed.hostname:
        raise ValueError("Invalid URL: missing hostname.")

    hostname = parsed.hostname.lower()
    if hostname in {"localhost", "metadata.google.internal"}:
        raise ValueError("Access to internal or metadata hosts is blocked.")

    try:
        addr_infos = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
    except socket.gaierror as exc:
        raise ValueError(f"Could not resolve hostname: {hostname}") from exc

    for info in addr_infos:
        ip_str = info[4][0]
        ip_obj = ipaddress.ip_address(ip_str)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_reserved
            or ip_obj.is_multicast
            or ip_obj.is_unspecified
        ):
            raise ValueError("Access to private, loopback, or link-local IP addresses is blocked.")

    return parsed.geturl()


def load_website(url: str) -> str:
    settings = get_settings()

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/149.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,text/plain;q=0.8,*/*;q=0.7",
        "Accept-Language": "en-US,en;q=0.9",
    }

    current_url = validate_safe_url(url)
    response = None

    for _ in range(MAX_REDIRECTS + 1):
        resp = requests.get(current_url, headers=headers, timeout=(5, 15), allow_redirects=False, stream=True)
        if resp.is_redirect or resp.is_permanent_redirect:
            location = resp.headers.get("location")
            resp.close()
            if not location:
                raise ValueError("Redirect response missing Location header.")
            current_url = validate_safe_url(urljoin(current_url, location))
            continue
        response = resp
        break

    if response is None:
        raise ValueError("Too many redirects.")

    try:
        response.raise_for_status()
        content_type = response.headers.get("content-type", "").lower()
        if "text/html" not in content_type and "text/plain" not in content_type:
            raise ValueError(f"Unsupported content type: {content_type}")

        chunks = []
        total_bytes = 0
        for chunk in response.iter_content(chunk_size=16384):
            if chunk:
                total_bytes += len(chunk)
                if total_bytes > MAX_DOWNLOAD_BYTES:
                    raise ValueError("Website content exceeds maximum allowed download size (2 MB).")
                chunks.append(chunk)

        raw_html = b"".join(chunks).decode(response.encoding or "utf-8", errors="replace")
    finally:
        response.close()

    soup = BeautifulSoup(raw_html, "html.parser")

    for tag in soup(["script", "style", "noscript", "nav", "footer", "header", "svg", "form", "aside"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else current_url

    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    cleaned_lines = []
    seen = set()
    total_chars = 0

    for line in lines:
        if len(line) <= 2:
            continue

        normalized = " ".join(line.split())
        if normalized in seen:
            continue

        seen.add(normalized)
        cleaned_lines.append(normalized)
        total_chars += len(normalized)

        if total_chars >= settings.max_source_chars:
            break

    final_text = "\n".join(cleaned_lines).strip()
    if not final_text:
        raise ValueError("Website loaded but no readable text was found.")

    final_text = final_text[: settings.max_source_chars]
    return f"Title: {title}\nURL: {current_url}\n\n{final_text}"
