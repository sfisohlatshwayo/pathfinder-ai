"""Central configuration for the Pathfinder AI multi-agent system."""

import os

# Model used by all agents. Override with the PATHFINDER_MODEL env var.
MODEL = os.getenv("PATHFINDER_MODEL", "gemini-2.5-flash")

# A stronger model for the agents that do the heavy synthesis/reasoning.
REASONING_MODEL = os.getenv("PATHFINDER_REASONING_MODEL", "gemini-2.5-pro")

# Default user identifier used by the web UI when none is supplied.
DEFAULT_USER_ID = os.getenv("PATHFINDER_USER_ID", "guest")

# Optional external API credentials. All integrations degrade gracefully
# (returning sample/best-effort data) when these are not set.
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")
SEARCH_API_KEY = os.getenv("SEARCH_API_KEY", "")
SEARCH_ENGINE_ID = os.getenv("SEARCH_ENGINE_ID", "")
