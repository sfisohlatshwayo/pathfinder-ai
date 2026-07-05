"""Job Search Agent.

An ADK agent that uses the Jobs MCP server to find relevant opportunities.
"""

from google.adk.agents import Agent
from config import MODEL
from agents._common import create_save_output_callback
from skills.jobs_skill import search_jobs

# Instructions for the job agent
JOB_INSTRUCTIONS = """
You are a career placement specialist. Your role is to identify relevant job 
opportunities for the user based on their career goals and skills.

User profile:
{user_profile?}

Skill assessment:
{skill_assessment?}

Use the 'search_jobs' tool to find the top 5 job listings related to the target role. 
If a location is mentioned in the profile, use it; otherwise default to 'remote'.

Output a JSON object with EXACTLY these keys:
{
  "listings": [
    {
      "title": "<job title>",
      "snippet": "<brief description>",
      "link": "<url>"
    }
  ],
  "market_note": "<short observation about current demand for this role>"
}

Output ONLY the JSON object.
"""

job_agent = Agent(
    name="job_agent",
    model=MODEL,
    instruction=JOB_INSTRUCTIONS,
    tools=[search_jobs],
    after_agent_callback=create_save_output_callback("job_search"),
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)