
"""GitHub MCP server.

Exposes the GitHub skill over the Model Context Protocol so any MCP-capable
client (including ADK's ``MCPToolset``) can use it as a distributed tool source.

Run it standalone:

    python mcp/github_server.py            # stdio transport (default)

Import the MCP SDK *before* adjusting sys.path so the installed ``mcp`` package
is never shadowed by this local ``mcp/`` directory.
"""

from mcp.server.fastmcp import FastMCP  # noqa: E402  (intentionally first)

import os
import sys

# Make the project root importable so we can reuse the shared skill logic.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from skills.github_skill import analyze_github_profile, suggest_portfolio_projects  # noqa: E402

mcp = FastMCP("pathfinder-github")


@mcp.tool()
def analyze_profile(username: str) -> dict:
    """Analyze a public GitHub profile and summarize demonstrated skills."""
    return analyze_github_profile(username)


@mcp.tool()
def portfolio_ideas(target_role: str, current_skills: list[str]) -> dict:
    """Suggest portfolio projects for a target role given current skills."""
    return suggest_portfolio_projects(target_role, current_skills)


if __name__ == "__main__":
    mcp.run()
