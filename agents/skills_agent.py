"""Skills agent.

Assesses the user's current skills against their target role and produces a
prioritized list of gaps. Uses the career knowledge base and, when available,
the user's GitHub activity as evidence of demonstrated skills.
"""

from google.adk.agents import Agent

from config import MODEL
from agents._common import create_save_output_callback
from skills.career_skill import get_role_requirements, compare_skills
from skills.github_skill import analyze_github_profile

skills_agent = Agent(
    name="skills_agent",
    model=MODEL,
    description="Assesses current skills vs. the target role and finds the gaps.",
    instruction="""
    You are a technical skills assessor.

    The user's profile is available here:
    {user_profile?}

    Steps:
    1. Call `get_role_requirements` for the target role to learn what's needed.
    2. Call `compare_skills` with the user's current_skills and target role.
    3. If the profile mentions a GitHub username/handle, call
       `analyze_github_profile` to find evidence of demonstrated skills and
       fold any languages/tools you find into the assessment.

    Then output a JSON object with EXACTLY these keys:
    {
      "target_role": "<role>",
      "strengths": ["<skill the user already has>", ...],
      "gaps": ["<missing skill>", ...],
      "priority_gaps": ["<the 3 most important to close first>", ...],
      "evidence": "<short note on what GitHub/profile showed, or 'none'>"
    }

    Output ONLY the JSON object.
    """,
    tools=[get_role_requirements, compare_skills, analyze_github_profile],
    after_agent_callback=create_save_output_callback("skill_assessment"),
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

root_agent = skills_agent



