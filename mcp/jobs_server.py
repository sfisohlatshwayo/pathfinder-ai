"""Jobs MCP server.

Finds relevant job opportunities for a target role and location. Uses Google
Programmable Search (Custom Search JSON API) when ``SEARCH_API_KEY`` and
``SEARCH_ENGINE_ID`` are set; otherwise returns a structured fallback.

    python mcp/jobs_server.py
"""

from mcp.server.fastmcp import FastMCP  # noqa: E402

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from skills.jobs_skill import search_jobs  # noqa: E402

mcp = FastMCP("pathfinder-jobs")


@mcp.tool()
def search_jobs(role: str, location: str = "remote", num_results: int = 5) -> dict:
    """Search for job opportunities related to a role."""
    return search_jobs(role, location, num_results)


if __name__ == "__main__":
    mcp.run()