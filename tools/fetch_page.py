import re

import requests
from shell import tool

from ._web import HEADERS, TIMEOUT, strip_tags
import requests


@tool("讀取網頁")
def fetch_page(url: str, max_chars: int = 3000) -> str:
    """打開一個網址，回傳網頁裡的文字內容。

    url: 要讀取的網址（要以 http:// 或 https:// 開頭）
    max_chars: 最多回傳幾個字
    """
    if not url.startswith(("http://", "https://")):
        return "網址要以 http:// 或 https:// 開頭。"

    try:
        page = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        page.raise_for_status()
    except Exception as error:
        return f"讀取失敗：{error}"

    # 先用網頁自己寫的編碼，沒有時用 requests 猜的編碼
    if not page.encoding or page.encoding.lower() == "iso-8859-1":
        page.encoding = page.apparent_encoding
    html = page.text

    # 去掉 script、style 和標籤，只留文字
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    text = re.sub(r"\s+", " ", strip_tags(html)).strip()

    if not text:
        return "這個網頁沒有可讀的文字內容。"
    if len(text) > max_chars:
        text = text[:max_chars] + "…（後面還有內容）"
    return text
