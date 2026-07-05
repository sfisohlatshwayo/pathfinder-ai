"""Job search skill using Google Custom Search API."""

import httpx
from config import SEARCH_API_KEY, SEARCH_ENGINE_ID

def search_jobs(role: str, location: str = "remote", num_results: int = 5) -> dict:
    """Search for job opportunities related to a role.

    Args:
        role: The job title or role to search for (e.g. "Senior Cloud Architect").
        location: The location for the job search. Defaults to "remote".
        num_results: Number of results to return (1-10).
    """
    if not (SEARCH_API_KEY and SEARCH_ENGINE_ID):
        return {
            "role": role,
            "available": False,
            "note": (
                "Set SEARCH_API_KEY and SEARCH_ENGINE_ID for live results. "
                "Until then, search the query manually on a search engine."
            ),
        }

    query = f"{role} jobs in {location}"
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
        return {"role": role, "available": False, "reason": str(exc)}

    jobs = [
        {
            "title": it.get("title"),
            "snippet": it.get("snippet"),
            "link": it.get("link"),
        }
        for it in items
    ]
    return {"role": role, "available": True, "jobs": jobs}