"""Search and web-scraping tools for the ResearchMind agents."""

from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from langchain_core.tools import tool
from tavily import TavilyClient


def create_web_search_tool(tavily_api_key: str):
    """Create a web search tool configured with a Tavily API key."""
    if not (tavily_api_key or "").strip():
        raise ValueError("Tavily API key is required and cannot be empty.")

    tavily = TavilyClient(api_key=tavily_api_key.strip())

    @tool
    def web_search(query: str) -> str:
        """Search the web for recent information on a topic and return titles, URLs, and snippets."""
        response = tavily.search(query=query, max_results=5)
        items = response.get("results", []) if isinstance(response, dict) else []
        if not items:
            return "No search results found."

        out = []
        for item in items:
            title = item.get("title", "Untitled")
            url = item.get("url", "")
            snippet = (item.get("content") or "")[:300]
            out.append(f"Title: {title}\nURL: {url}\nSnippet: {snippet}\n")
        return "\n----\n".join(out)

    return web_search


@tool
def scrape_url(url: str) -> str:
    """Fetch and return cleaned visible text (up to 3000 chars) from an HTTP(S) URL."""
    parsed = urlparse((url or "").strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return f"Invalid URL (only http/https URLs are supported): {url}"

    try:
        resp = requests.get(
            url.strip(),
            timeout=8,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        text = soup.get_text(separator=" ", strip=True)
        return text[:3000] if text else "Page returned no readable text."
    except (requests.RequestException, ValueError) as exc:
        return f"Could not scrape URL: {exc}"
