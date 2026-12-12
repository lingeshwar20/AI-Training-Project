import re

from dotenv import load_dotenv
from langchain_tavily import TavilySearch

load_dotenv() 

search_tool = TavilySearch(max_results=3)

INJECTION = re.compile(
    r"ignore (all |any )?(previous|prior|above) instructions"
    r"|disregard (all |any )?(previous|prior|above)"
    r"|you are now"
    r"|system prompt"
    r"|do not tell the user",
    re.IGNORECASE,
)


def clean(text: str, max_chars: int) -> str:
    """Strip HTML, collapse whitespace, drop instruction-like text, cap the length."""
    text = re.sub(r"(?:<[^>]+>|\s)+", " ", text or "").strip()
    if INJECTION.search(text):
        return "[removed: looked like an instruction to the AI]"
    return text[:max_chars]


def safe_web_search(query: str) -> list[dict]:
    """Web results as plain data (title, url, snippet). Never sent to the LLM."""
    try:
        results = search_tool.invoke({"query": query}).get("results", [])
    except Exception as e:
        print("Web search failed:", e)
        return []

    return [
        {
            "title": clean(r.get("title"), 120),
            "url": r["url"],
            "snippet": clean(r.get("content"), 400),
        }
        for r in results
        if r.get("url", "").startswith("https://")
    ]
