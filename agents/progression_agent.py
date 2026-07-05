"""Career Progression Agent."""

from google.adk.agents import Agent
from config import MODEL
from agents._common import create_save_output_callback
from skills.progression_skill import get_progression_path

PROGRESSION_INSTRUCTIONS = """
You are a career growth strategist. Your role is to map out the long-term 
progression for the user beyond their immediate target role.

User profile:
{user_profile?}

Step:
1. Call `get_progression_path` for the user's target role.

Output a JSON object with EXACTLY these keys:
{
  "trajectory": ["<role 1>", "<role 2>", "<role 3>"],
  "growth_milestones": ["<milestone 1>", ...],
  "long_term_advice": "<a sentence of advice for long-term career health>"
}

Output ONLY the JSON object.
"""

progression_agent = Agent(
    name="progression_agent",
    model=MODEL,
    description="Maps out long-term career growth and milestones.",
    instruction=PROGRESSION_INSTRUCTIONS,
    tools=[get_progression_path],
    after_agent_callback=create_save_output_callback("career_progression"),
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)