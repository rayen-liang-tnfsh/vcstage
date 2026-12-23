"""搜尋網路時共用的程式。底線開頭的檔案不會變成工具。"""

from __future__ import annotations

import html
import re
from urllib.parse import parse_qs, urlparse

import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
}
TIMEOUT = 10


def strip_tags(text: str) -> str:
    """把 HTML 標籤拿掉，留下純文字。"""
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(re.sub(r"\s+", " ", text)).strip()


def real_url(href: str) -> str:
    """DuckDuckGo 的連結有時是跳轉網址，要把真正的網址拿出來。"""
    if href.startswith("//"):
        href = "https:" + href
    parsed = urlparse(href)
    if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
        target = parse_qs(parsed.query).get("uddg")
        if target:
            return target[0]
    return href


def search(query: str, count: int) -> list[dict]:
    """用 DuckDuckGo 的 HTML 版搜尋，回傳前 count 筆結果（標題、網址、摘要）。"""
    page = requests.post("https://html.duckduckgo.com/html/",
                         data={"q": query}, headers=HEADERS, timeout=TIMEOUT)
    page.raise_for_status()
    page.encoding = "utf-8"
    text = page.text

    links = re.findall(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, re.S)
    snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', text, re.S)

    results = []
    for i, (href, title) in enumerate(links[:count]):
        snippet = strip_tags(snippets[i]) if i < len(snippets) else ""
        results.append({
            "title": strip_tags(title),
            "url": real_url(html.unescape(href)),
            "snippet": snippet,
        })
    return results
