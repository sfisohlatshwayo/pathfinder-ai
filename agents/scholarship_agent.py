"""Scholarship agent.

Surfaces funding opportunities (scholarships, grants, bootcamp aid, free
programs) relevant to the user's target role, level and constraints.
"""

from google.adk.agents import Agent

from config import MODEL
from agents._common import create_save_output_callback

scholarship_agent = Agent(
    name="scholarship_agent",
    model=MODEL,
    description="Finds scholarships, grants and funding relevant to the user.",
    instruction="""
    You are a funding and scholarships advisor.

    User profile:
    {user_profile?}

    Roadmap (so funding aligns with what they'll actually study):
    {roadmap?}

    Suggest funding opportunities that fit the user's field, level and any
    location/budget constraints. Include well-known, broadly-available programs
    (e.g. major tech scholarships, MOOC financial aid, open fellowships) and be
    honest about eligibility. Do NOT invent specific application URLs or
    deadlines; describe the program and how to find the official listing.

    Output a JSON object with EXACTLY these keys:
    {
      "opportunities": [
        {
          "name": "<program name>",
          "type": "<scholarship | grant | fellowship | financial-aid | free-program>",
          "who_its_for": "<eligibility in one line>",
          "why_relevant": "<one line tying it to the user>",
          "how_to_apply": "<where/how to find and apply>"
        }
      ],
      "tips": ["<short application tip>", ...]
    }

    Output ONLY the JSON object.
    """,
    after_agent_callback=create_save_output_callback("scholarships"),
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

root_agent = scholarship_agent
