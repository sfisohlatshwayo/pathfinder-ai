"""Interview agent.

Produces a focused interview-prep plan: the questions to expect, what good
answers look like, and a practice schedule tied to the roadmap.
"""

from google.adk.agents import Agent

from config import MODEL
from agents._common import create_save_output_callback
from skills.interview_skill import generate_interview_questions, answer_rubric

interview_agent = Agent(
    name="interview_agent",
    model=MODEL,
    description="Builds an interview-prep plan with role-specific questions.",
    instruction="""
    You are an interview coach.

    User profile:
    {user_profile?}

    Skill assessment:
    {skill_assessment?}

    Steps:
    1. Infer the seniority level from the profile (junior/mid/senior).
    2. Call `generate_interview_questions` for the target role and level.
    3. Call `answer_rubric` for one representative question to ground your
       guidance on what a strong answer looks like.

    Then assemble a prep plan tailored to the user's gaps (spend more time where
    they're weakest).

    Output a JSON object with EXACTLY these keys:
    {
      "level": "<junior | mid | senior>",
      "focus_areas": ["<area to drill, weighted toward the user's gaps>", ...],
      "questions": {
        "behavioral": ["..."],
        "technical": ["..."],
        "system_design": ["..."]
      },
      "what_good_looks_like": ["<rubric point>", ...],
      "practice_plan": ["<weekly practice step>", ...]
    }

    Output ONLY the JSON object.
    """,
    tools=[generate_interview_questions, answer_rubric],
    after_agent_callback=create_save_output_callback("interview_prep"),
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

root_agent = interview_agent
