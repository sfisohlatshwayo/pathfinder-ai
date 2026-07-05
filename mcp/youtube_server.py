"""YouTube MCP server.

Finds learning videos/channels for a topic. Uses the YouTube Data API v3 when
``YOUTUBE_API_KEY`` is set; otherwise returns a small curated fallback so the
tool always responds.

    python mcp/youtube_server.py
"""

from mcp.server.fastmcp import FastMCP  # noqa: E402  (intentionally first)

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx  # noqa: E402

from config import YOUTUBE_API_KEY  # noqa: E402

mcp = FastMCP("pathfinder-youtube")

_FALLBACK = {
    "available": False,
    "note": "Set YOUTUBE_API_KEY for live results. Showing general guidance.",
    "suggestions": [
        "Search YouTube for '<topic> full course' and sort by view count.",
        "Look for recent uploads (last 1-2 years) to avoid outdated tooling.",
        "Prefer channels with a structured playlist over one-off videos.",
    ],
}


@mcp.tool()
def find_learning_videos(topic: str, max_results: int = 5) -> dict:
    """Find learning videos for a topic.

    Args:
        topic: What the user wants to learn, e.g. "PyTorch fundamentals".
        max_results: How many videos to return (1-10).
    """
    if not YOUTUBE_API_KEY:
        return {"topic": topic, **_FALLBACK}

    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(
                "https://www.googleapis.com/youtube/v3/search",
                params={
                    "key": YOUTUBE_API_KEY,
                    "q": f"{topic} tutorial course",
                    "part": "snippet",
                    "type": "video",
                    "maxResults": max(1, min(max_results, 10)),
                    "relevanceLanguage": "en",
                },
            )
            resp.raise_for_status()
            items = resp.json().get("items", [])
    except (httpx.HTTPError, ValueError) as exc:
        return {"topic": topic, "available": False, "reason": str(exc)}

    videos = [
        {
            "title": it["snippet"]["title"],
            "channel": it["snippet"]["channelTitle"],
            "url": f"https://www.youtube.com/watch?v={it['id']['videoId']}",
            "published": it["snippet"].get("publishedAt"),
        }
        for it in items
        if it.get("id", {}).get("videoId")
    ]
    return {"topic": topic, "available": True, "videos": videos}


if __name__ == "__main__":
    mcp.run()
