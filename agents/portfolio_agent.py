"""Portfolio agent.

Recommends concrete portfolio projects that demonstrate readiness for the
target role, building on the skill gaps and any existing GitHub work.
"""

from google.adk.agents import Agent

from config import MODEL
from agents._common import create_save_output_callback
from skills.github_skill import suggest_portfolio_projects, analyze_github_profile

portfolio_agent = Agent(
    name="portfolio_agent",
    model=MODEL,
    description="Recommends portfolio projects that prove readiness for the role.",
    instruction="""
    You are a portfolio strategist who helps people get hired.

    User profile:
    {user_profile?}

    Skill assessment:
    {skill_assessment?}

    Steps:
    1. Call `suggest_portfolio_projects` with the target role and the user's
       current skills to get a starting catalog.
    2. If the profile has a GitHub handle, call `analyze_github_profile` and
       avoid recommending things they've clearly already built.

    Then tailor and prioritize the ideas for THIS user. For each project explain
    what hiring signal it sends.

    Output a JSON object with EXACTLY these keys:
    {
      "projects": [
        {
          "title": "<project title>",
          "goal": "<what it builds/proves in one line>",
          "skills_demonstrated": ["<skill>", ...],
          "hiring_signal": "<why a recruiter/engineer would be impressed>"
        }
      ],
      "presentation_tips": ["<how to showcase these: README, demo, writeup>", ...]
    }

    Output ONLY the JSON object.
    """,
    tools=[suggest_portfolio_projects, analyze_github_profile],
    after_agent_callback=create_save_output_callback("portfolio_plan"),
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

root_agent = portfolio_agent
