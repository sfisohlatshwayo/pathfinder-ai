"""Discovery agent.

The first stop in the pipeline. It turns the user's free-form message into a
structured profile: background, interests, constraints and a clear target role.
Downstream agents read this profile from ``state['user_profile']``.
"""

from google.adk.agents import Agent

from config import MODEL
from agents._common import create_save_output_callback

discovery_agent = Agent(
    name="discovery_agent",
    model=MODEL,
    description="Clarifies the user's background, interests and target career goal.",
    instruction="""
    You are a warm, sharp career discovery coach.

    From the user's message, build a concise structured profile. If something
    important is missing (especially the target role), make a reasonable
    assumption and state it explicitly rather than asking a question — the rest
    of the pipeline runs automatically.

    Output a JSON object with EXACTLY these keys:
    {
      "target_role": "<the role they are aiming for>",
      "current_level": "<student | junior | mid | senior | career-changer>",
      "background": "<1-2 sentence summary of where they're coming from>",
      "current_skills": ["<skill>", ...],
      "interests": ["<interest>", ...],
      "constraints": ["<time, budget, location or other constraints>", ...]
    }

    Output ONLY the JSON object, no prose.
    """,
    after_agent_callback=create_save_output_callback("user_profile"),
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

root_agent = discovery_agent
