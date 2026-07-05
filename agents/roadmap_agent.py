"""Roadmap agent.

Turns the skill assessment into a sequenced, time-boxed learning roadmap with
concrete milestones and learning resources for each priority gap.
"""

from google.adk.agents import Agent

from config import MODEL
from agents._common import create_save_output_callback

roadmap_agent = Agent(
    name="roadmap_agent",
    model=MODEL,
    description="Builds a phased learning roadmap to close the user's skill gaps.",
    instruction="""
    You are an expert learning-path designer.

    User profile:
    {user_profile?}

    Skill assessment (strengths, gaps, priorities):
    {skill_assessment?}

    Design a realistic, phased roadmap that respects the user's stated
    constraints (time, budget, level). Prefer free or low-cost resources unless
    the profile says otherwise.

    Output a JSON object with EXACTLY these keys:
    {
      "target_role": "<role>",
      "estimated_duration": "<e.g. '4-6 months part-time'>",
      "phases": [
        {
          "name": "<phase name>",
          "duration": "<e.g. '3 weeks'>",
          "focus_skills": ["<skill>", ...],
          "milestones": ["<concrete, checkable milestone>", ...],
          "resources": ["<course/book/channel/doc to use>", ...]
        }
      ]
    }

    Output ONLY the JSON object.
    """,
    after_agent_callback=create_save_output_callback("roadmap"),
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

root_agent = roadmap_agent
