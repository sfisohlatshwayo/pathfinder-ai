"""Reusable skills (tools) shared across Pathfinder agents.

Each skill is a plain Python function with type hints and a clear docstring so
it can be passed directly to a Google ADK ``Agent`` as a tool (ADK auto-wraps
callables as ``FunctionTool``). The same functions back the standalone MCP
servers in ``mcp/``.
"""
