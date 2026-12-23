from shell import tool

from ._web import search


@tool("搜尋網路")
def search_web(query: str, count: int = 5) -> str:
    """上網搜尋資料，回傳前幾筆結果的標題、網址和摘要。

    query: 要搜尋的關鍵字
    count: 要回傳幾筆結果（最多 10 筆）
    """
    count = max(1, min(count, 10))   # 太多筆會讓回答太長
    try:
        results = search(query, count)
    except Exception as error:
        return f"搜尋失敗：{error}"

    if not results:
        return f"找不到「{query}」的搜尋結果。"

    lines = [f"「{query}」的搜尋結果（{len(results)} 筆）："]
    for i, item in enumerate(results, 1):
        lines.append(f"{i}. {item['title']}")
        lines.append(f"   {item['url']}")
        if item["snippet"]:
            lines.append(f"   {item['snippet']}")
    return "\n".join(lines)
