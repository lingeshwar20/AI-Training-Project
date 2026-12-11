import os
import re
from dotenv import load_dotenv
from langchain_tavily import TavilySearch

load_dotenv()

search_tool = TavilySearch(max_results=3)

# Phrases that look like instructions aimed at the AI
INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) instructions",
    r"disregard (all |any )?(previous|prior|above)",
    r"you are now",
    r"system prompt",
    r"act as",
    r"reveal .*(key|password|secret)",
    r"api[_ ]?key",
    r"do not tell the user",
    r"<\s*script",
]

MAX_SNIPPET_CHARS = 400


def clean_snippet(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")       # strip HTML tags
    text = re.sub(r"\s+", " ", text).strip()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            return "[removed: snippet looked like an instruction to the AI]"
    return text[:MAX_SNIPPET_CHARS]


def safe_web_search(query: str) -> list[dict]:
    """Returns cleaned web results: title, url, snippet. Treated as data only."""
    try:
        raw = search_tool.invoke({"query": query})
    except Exception as e:
        print("Web search failed:", e)
        return []

    results = raw.get("results", []) if isinstance(raw, dict) else []

    cleaned = []
    for r in results:
        url = r.get("url", "")
        if not url.startswith("https://"):            # https only
            continue
        cleaned.append({
            "title": clean_snippet(r.get("title", ""))[:120],
            "url": url,
            "snippet": clean_snippet(r.get("content", "")),
        })
    return cleaned