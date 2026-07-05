"""Web search MCP server.

General web search backing the scholarship/roadmap research. Uses Google
Programmable Search (Custom Search JSON API) when ``SEARCH_API_KEY`` and
``SEARCH_ENGINE_ID`` are set; otherwise returns a structured fallback.

    python mcp/search_server.py
"""

from mcp.server.fastmcp import FastMCP  # noqa: E402  (intentionally first)

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx  # noqa: E402

from config import SEARCH_API_KEY, SEARCH_ENGINE_ID  # noqa: E402

mcp = FastMCP("pathfinder-search")


@mcp.tool()
def web_search(query: str, num_results: int = 5) -> dict:
    """Run a web search and return titles, snippets and links.

    Args:
        query: The search query.
        num_results: Number of results to return (1-10).
    """
    if not (SEARCH_API_KEY and SEARCH_ENGINE_ID):
        return {
            "query": query,
            "available": False,
            "note": (
                "Set SEARCH_API_KEY and SEARCH_ENGINE_ID for live results. "
                "Until then, search the query manually on a search engine."
            ),
        }

    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(
                "https://www.googleapis.com/customsearch/v1",
                params={
                    "key": SEARCH_API_KEY,
                    "cx": SEARCH_ENGINE_ID,
                    "q": query,
                    "num": max(1, min(num_results, 10)),
                },
            )
            resp.raise_for_status()
            items = resp.json().get("items", [])
    except (httpx.HTTPError, ValueError) as exc:
        return {"query": query, "available": False, "reason": str(exc)}

    results = [
        {
            "title": it.get("title"),
            "snippet": it.get("snippet"),
            "link": it.get("link"),
        }
        for it in items
    ]
    return {"query": query, "available": True, "results": results}


if __name__ == "__main__":
    mcp.run()
