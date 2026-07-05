# """Pathfinder orchestrator.

# Composes the individual agents into one pipeline using ``SequentialAgent`` (with
# a ``ParallelAgent`` fan-out for the independent advisory agents).

# Flow:

#     discovery → skills → roadmap → ┌ scholarship ┐
#                                    ├ portfolio   ┤ (parallel) → synthesizer
#                                    └ interview   ┘

# Each agent writes its structured output to shared session state; the final
# synthesizer reads all of it and produces a single human-readable plan.
# """

# from google.adk.agents import Agent, SequentialAgent, ParallelAgent

# from config import REASONING_MODEL
# from agents._common import create_save_output_callback
# from agents.discovery_agent import discovery_agent
# from agents.skills_agent import skills_agent
# from agents.roadmap_agent import roadmap_agent
# from agents.scholarship_agent import scholarship_agent
# from agents.portfolio_agent import portfolio_agent
# from agents.interview_agent import interview_agent

# # --- Fan-out: the three advisory agents are independent, so run them together.
# advisory_fanout = ParallelAgent(
#     name="advisory_fanout",
#     description="Runs scholarship, portfolio and interview prep concurrently.",
#     sub_agents=[scholarship_agent, portfolio_agent, interview_agent],
# )

# # --- Synthesizer: turns all the structured state into one readable plan.
# synthesizer = Agent(
#     name="synthesizer",
#     model=REASONING_MODEL,
#     description="Combines all agent outputs into a single career plan.",
#     instruction="""
#     You are the lead career strategist. Combine the work of the whole team into
#     one motivating, well-structured plan for the user.

#     Profile:        {user_profile?}
#     Skill gaps:     {skill_assessment?}
#     Roadmap:        {roadmap?}
#     Scholarships:   {scholarships?}
#     Portfolio:      {portfolio_plan?}
#     Interview prep: {interview_prep?}

#     Write a clean Markdown document with these sections:
#     1. `# Your Pathfinder Plan: <target role>` — one-paragraph summary.
#     2. `## Where you are now` — strengths and the key gaps.
#     3. `## Your learning roadmap` — the phases as a readable list with milestones.
#     4. `## Build your portfolio` — the recommended projects and the signal each sends.
#     5. `## Funding your journey` — relevant scholarships/grants and tips.
#     6. `## Interview preparation` — focus areas, sample questions, and a practice plan.
#     7. `## Your next 7 days` — 3-5 concrete actions to start immediately.

#     Be specific and encouraging. Use the data above; do not invent facts that
#     contradict it. Output only the Markdown document.
#     """,
#     after_agent_callback=create_save_output_callback("final_plan"),
#     disallow_transfer_to_parent=True,
#     disallow_transfer_to_peers=True,
# )

# # --- Root pipeline.
# root_agent = SequentialAgent(
#     name="pathfinder_orchestrator",
#     description=(
#         "End-to-end career pathfinder: discovers the user's goal, assesses "
#         "skills, builds a roadmap, and adds funding, portfolio and interview "
#         "guidance before synthesizing a single plan."
#     ),
#     sub_agents=[
#         discovery_agent,
#         skills_agent,
#         roadmap_agent,
#         advisory_fanout,
#         synthesizer,
#     ],
# )



"""
Pathfinder orchestrator.

Composes the individual agents into one pipeline using SequentialAgent with a
ParallelAgent fan-out for advisory agents.

Adds PHASE-level logging for better demo visibility.
"""
# import time
# from google.adk.agents import Agent, SequentialAgent, ParallelAgent

# from config import REASONING_MODEL
# from agents._common import (
#     create_save_output_callback,
#     log_start,
#     log_end,
# )

# from agents.discovery_agent import discovery_agent
# from agents.skills_agent import skills_agent
# from agents.roadmap_agent import roadmap_agent
# from agents.scholarship_agent import scholarship_agent
# from agents.portfolio_agent import portfolio_agent
# from agents.interview_agent import interview_agent

# now = time.time()
# AGENT_TIMELINE = {}

# WORKFLOW_METRICS = {
#     "start_time": None,
#     "end_time": None,
#     "total_duration": None,
#     "phases": {}
# }

# def print_execution_summary():

#     print("\n" + "=" * 50)
#     print("🏁 PATHFINDER AI EXECUTION COMPLETE")
#     print("=" * 50)

#     print(
#         f"\nTotal execution time : "
#         f"{WORKFLOW_METRICS['total_duration']:.2f} sec\n"
#     )

#     print("Phase Summary")
#     print("──────────────────────────────────")

#     pretty_names = {
#         "PHASE 1: DISCOVERY": "Discovery",
#         "PHASE 2: SKILLS ANALYSIS": "Skills Analysis",
#         "PHASE 3: ROADMAP BUILDING": "Roadmap Building",
#         "PHASE 4: ADVISORY SYSTEM": "Advisory Agents",
#         "PHASE 5: FINAL SYNTHESIS": "Final Synthesis",
#     }

#     for phase, metrics in WORKFLOW_METRICS["phases"].items():

#         label = pretty_names.get(phase, phase)

#         print(
#             f"✓ {label:<22}"
#             f"{metrics['duration_seconds']:>6.2f} s"
#         )

#     print("\nOverall Status : SUCCESS")

#     print("=" * 50)

# # =========================
# # WRAPPER FOR PHASE LOGGING
# # =========================
# def wrap_with_phase(agent, phase_name: str):
#     """
#     Adds visible lifecycle logging around each agent execution.
#     Works reliably for SequentialAgent flow.
#     """

#     def before_callback(callback_context, **kwargs):
#         log_start(phase_name)
#         # start timer
#         # AGENT_TIMELINE[phase_name] = {
#         #     "start_time": time.time()
    
#         # }

#         # Record workflow start once
#         if WORKFLOW_METRICS["start_time"] is None:
#             WORKFLOW_METRICS["start_time"] = now

#         WORKFLOW_METRICS["phases"][phase_name] = {
#             "start_time": now
#         }
            
#     def after_callback(callback_context, **kwargs):
#         end = time.time()
 

#         # compute duration
#         # start = AGENT_TIMELINE[phase_name]["start_time"]
#         # duration = end - start

#         # AGENT_TIMELINE[phase_name].update({
#         #     "end_time": end,
#         #     "duration_seconds": round(duration, 3)
#         # })
#         start = WORKFLOW_METRICS["phases"][phase_name]["start_time"]

        

#         duration = end - start

#         WORKFLOW_METRICS["phases"][phase_name].update({
#             "end_time": end,
#             "duration_seconds": round(duration, 2)
#         })
#         log_end(phase_name)


#         if phase_name == "PHASE 5: FINAL SYNTHESIS":

#             WORKFLOW_METRICS["end_time"] = end

#             WORKFLOW_METRICS["total_duration"] = round(
#                 WORKFLOW_METRICS["end_time"] -
#                 WORKFLOW_METRICS["start_time"],
#                 2,
#             )

#             print_execution_summary()
#         else:
            
#             # optional debug print
#             print(f"⏱️ {phase_name} took {duration:.2f}s")

    


#     # return Agent(
#     #     name=agent.name,
#     #     model=getattr(agent, "model", None),
#     #     instruction=getattr(agent, "instruction", None),
#     #     description=getattr(agent, "description", None),
#     #     tools=getattr(agent, "tools", None),
#     #     before_agent_callback=before_callback,
#     #     after_agent_callback=getattr(agent, "after_agent_callback", None),
#     # )

#     return Agent(
#         name=agent.name,
#         model=getattr(agent, "model", None),
#         instruction=getattr(agent, "instruction", None),
#         description=getattr(agent, "description", None),
#         tools=getattr(agent, "tools", None),
#         before_agent_callback=before_callback,
#         after_agent_callback=after_callback,
#      )

# # =========================
# # ADVISORY FANOUT (PARALLEL)
# # =========================
# # advisory_fanout = ParallelAgent(
# #     name="advisory_fanout",
# #     description="Runs scholarship, portfolio and interview prep concurrently.",
# #     sub_agents=[
# #         scholarship_agent,
# #         portfolio_agent,
# #         interview_agent,
# #     ],
# # )

# def advisory_stage():
#     def before_callback(callback_context, **kwargs):
#         print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
#         print("🟢 PHASE 4: ADVISORY SYSTEM (PARALLEL)")
#         print("   ├ Scholarship Agent")
#         print("   ├ Portfolio Agent")
#         print("   └ Interview Agent")
#         print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

#     return ParallelAgent(
#         name="advisory_fanout",
#         description="Runs scholarship, portfolio and interview prep concurrently.",
#         sub_agents=[
#             scholarship_agent,
#             portfolio_agent,
#             interview_agent,
#         ],
#         before_agent_callback=before_callback,
#     )

# # Removed global call to prevent duplicate parent assignment error
# # advisory_fanout = advisory_stage()

# # =========================
# # SYNTHESIZER
# # =========================
# synthesizer = Agent(
#     name="synthesizer",
#     model=REASONING_MODEL,
#     description="Combines all agent outputs into a single career plan.",
#     instruction="""
#     You are the lead career strategist. Combine all outputs into a single
#     structured and motivating career plan.

#     Profile:        {user_profile?}
#     Skill gaps:     {skill_assessment?}
#     Roadmap:        {roadmap?}
#     Scholarships:   {scholarships?}
#     Portfolio:      {portfolio_plan?}
#     Interview prep: {interview_prep?}

#     Output a clean Markdown document:

#     1. # Your Pathfinder Plan: <target role>
#     2. ## Where you are now
#     3. ## Your learning roadmap
#     4. ## Build your portfolio
#     5. ## Funding your journey
#     6. ## Interview preparation
#     7. ## Your next 7 days
#     """,
#     after_agent_callback=create_save_output_callback("final_plan"),
#     disallow_transfer_to_parent=True,
#     disallow_transfer_to_peers=True,
# )


# # =========================
# # ROOT PIPELINE
# # =========================
# root_agent = SequentialAgent(
#     name="pathfinder_orchestrator",
#     description="End-to-end AI career pathfinder system with multi-agent coordination.",
#     sub_agents=[
#         wrap_with_phase(discovery_agent, "PHASE 1: DISCOVERY"),
#         wrap_with_phase(skills_agent, "PHASE 2: SKILLS ANALYSIS"),
#         wrap_with_phase(roadmap_agent, "PHASE 3: ROADMAP BUILDING"),

#         # NOTE: Parallel section (no guaranteed phase hooks inside ADK runtime)
#         # We call advisory_stage() here once. We do not use wrap_with_phase
#         # because it would re-instantiate the ParallelAgent as a base Agent,
#         # losing its sub-agents. The logging is now handled via callback.
#         advisory_stage(),

#         wrap_with_phase(
#             synthesizer,
#             "PHASE 5: FINAL SYNTHESIS"
#         ),
#     ],
# )





# import time
# from google.adk.agents import Agent, SequentialAgent, ParallelAgent

# from config import REASONING_MODEL
# from agents._common import (
#     create_save_output_callback,
#     log_start,
#     log_end,
# )

# from agents.discovery_agent import discovery_agent
# from agents.skills_agent import skills_agent
# from agents.roadmap_agent import roadmap_agent
# from agents.scholarship_agent import scholarship_agent
# from agents.portfolio_agent import portfolio_agent
# from agents.interview_agent import interview_agent
# from datetime import datetime

# # ==========================================================
# # METRICS
# # ==========================================================

# WORKFLOW_METRICS = {
#     "start_time": None,
#     "end_time": None,
#     "total_duration": None,
#     "phases": {}
# }



# def fmt(ts):
#     return datetime.fromtimestamp(ts).strftime("%H:%M:%S.%f")[:-3]


# def start_phase(name):
#     if WORKFLOW_METRICS["start_time"] is None:
#         WORKFLOW_METRICS["start_time"] = time.time()

#     WORKFLOW_METRICS["phases"][name] = {
#         "start_time": time.time()
#     }


# def finish_phase(name):

#     end_time = time.time()
#     start_time = WORKFLOW_METRICS["phases"][name]["start_time"]
#     duration = end_time - start_time

#     end_str = fmt(end_time)
#     start_str = fmt(start_time)

#     WORKFLOW_METRICS["phases"][name].update({
#         "end_time": end_str,
#         "duration_seconds": round(duration, 2)
#     })

#     print(
#         f"{name}\n"
#         f"   Start : {start_str}\n"
#         f"   End   : {end_str}\n"
#         f"   Took  : {duration:.2f}s"
#     )

#     print(f"⏱️ {name} took {duration:.2f}s")


# def print_execution_summary():

#     WORKFLOW_METRICS["end_time"] = time.time()

#     WORKFLOW_METRICS["total_duration"] = round(
#         WORKFLOW_METRICS["end_time"]
#         - WORKFLOW_METRICS["start_time"],
#         2,
#     )

#     print("\n" + "=" * 50)
#     print("🏁 PATHFINDER AI EXECUTION COMPLETE")
#     print("=" * 50)

#     print(
#         f"\nTotal execution time : "
#         f"{WORKFLOW_METRICS['total_duration']:.2f} sec\n"
#     )

#     print("Phase Summary")
#     print("──────────────────────────────────")

#     pretty = {
#         "PHASE 1: DISCOVERY": "Discovery",
#         "PHASE 2: SKILLS ANALYSIS": "Skills Analysis",
#         "PHASE 3: ROADMAP BUILDING": "Roadmap Building",
#         "PHASE 4: ADVISORY SYSTEM": "Advisory Agents",
#         "PHASE 5: FINAL SYNTHESIS": "Final Synthesis",
#     }

#     for phase in pretty:

#         if phase not in WORKFLOW_METRICS["phases"]:
#             continue

#         duration = WORKFLOW_METRICS["phases"][phase]["duration_seconds"]

#         print(
#             f"✓ {pretty[phase]:<22}"
#             f"{duration:>6.2f} s"
#         )

#     print("\nOverall Status : SUCCESS")
#     print("=" * 50)


# # ==========================================================
# # WRAPPER
# # ==========================================================

# def wrap_with_phase(agent, phase_name):

#     def before_callback(callback_context, **kwargs):

#         log_start(phase_name)

#         start_phase(phase_name)

#     def after_callback(callback_context, **kwargs):

#         log_end(phase_name)

#         finish_phase(phase_name)



#         if phase_name == "PHASE 5: FINAL SYNTHESIS":
#             print_execution_summary()

#     return Agent(
#         name=agent.name,
#         model=getattr(agent, "model", None),
#         description=getattr(agent, "description", None),
#         instruction=getattr(agent, "instruction", None),
#         tools=getattr(agent, "tools", None),
#         before_agent_callback=before_callback,
#         after_agent_callback=after_callback,
#     )


# # ==========================================================
# # PARALLEL ADVISORY STAGE
# # ==========================================================

# def advisory_stage():

#     def before_callback(callback_context, **kwargs):

#         phase = "PHASE 4: ADVISORY SYSTEM"

#         log_start(phase)

#         print("   ├ Scholarship Agent")
#         print("   ├ Portfolio Agent")
#         print("   └ Interview Agent")

#         start_phase(phase)


#     def after_callback(callback_context, **kwargs):

#         phase = "PHASE 4: ADVISORY SYSTEM"

#         log_end(phase)

#         finish_phase(phase)

#     return ParallelAgent(
#         name="advisory_fanout",
#         description="Runs scholarship, portfolio and interview prep concurrently.",
#         sub_agents=[
#             scholarship_agent,
#             portfolio_agent,
#             interview_agent,
#         ],
#         before_agent_callback=before_callback,
#         after_agent_callback=after_callback,
#     )


# # ==========================================================
# # SYNTHESIZER
# # ==========================================================

# synthesizer = Agent(
#     name="synthesizer",
#     model=REASONING_MODEL,
#     description="Combines all agent outputs into one career plan.",
#     instruction="""
#     Combine all outputs into one structured career plan.

#     Profile:        {user_profile?}
#     Skill gaps:     {skill_assessment?}
#     Roadmap:        {roadmap?}
#     Scholarships:   {scholarships?}
#     Portfolio:      {portfolio_plan?}
#     Interview prep: {interview_prep?}
#     """,
#     after_agent_callback=create_save_output_callback("final_plan"),
# )


# # ==========================================================
# # ROOT
# # ==========================================================

# root_agent = SequentialAgent(
#     name="pathfinder_orchestrator",
#     description="End-to-end AI career pathfinder.",
#     sub_agents=[
#         wrap_with_phase(discovery_agent, "PHASE 1: DISCOVERY"),
#         wrap_with_phase(skills_agent, "PHASE 2: SKILLS ANALYSIS"),
#         wrap_with_phase(roadmap_agent, "PHASE 3: ROADMAP BUILDING"),
#         advisory_stage(),
#         wrap_with_phase(synthesizer, "PHASE 5: FINAL SYNTHESIS"),
#     ],
# )



import os
import time
from google.adk.agents import Agent, SequentialAgent, ParallelAgent

from config import REASONING_MODEL
from agents._common import (
    create_save_output_callback,
    log_start,
    log_end,
)

from agents.discovery_agent import discovery_agent
from agents.skills_agent import skills_agent
from agents.roadmap_agent import roadmap_agent
from agents.scholarship_agent import scholarship_agent
from agents.portfolio_agent import portfolio_agent
from agents.interview_agent import interview_agent
from agents.job_agent import job_agent
from agents.progression_agent import progression_agent


# ==================================================
# METRICS STORE
# ==================================================
WORKFLOW_METRICS = {
    "start_time": None,
    "end_time": None,
    "total_duration": None,
    "phases": {}
}


# ==================================================
# SUMMARY
# ==================================================
def print_execution_summary():
    print("\n" + "=" * 50)
    print("🏁 PATHFINDER AI EXECUTION COMPLETE")
    print("=" * 50)

    print(f"\nTotal execution time : {WORKFLOW_METRICS['total_duration']:.2f} sec\n")

    print("Phase Summary")
    print("──────────────────────────────────")

    pretty = {
        "PHASE 1: DISCOVERY": "Discovery",
        "PHASE 2: SKILLS ANALYSIS": "Skills Analysis",
        "PHASE 3: ROADMAP BUILDING": "Roadmap Building",
        "PHASE 4: ADVISORY SYSTEM": "Advisory Agents",
        "PHASE 5: FINAL SYNTHESIS": "Final Synthesis",
    }

    for phase, m in WORKFLOW_METRICS["phases"].items():
        label = pretty.get(phase, phase)
        print(f"✓ {label:<22}{m['duration']:.2f} s")

    print("\nOverall Status : SUCCESS")
    print("=" * 50)


# ==================================================
# PHASE WRAPPER
# ==================================================
def wrap_with_phase(agent, phase_name: str):

    def before_callback(callback_context, **kwargs):
        log_start(phase_name)

        start = time.time()

        if WORKFLOW_METRICS["start_time"] is None:
            WORKFLOW_METRICS["start_time"] = start

        WORKFLOW_METRICS["phases"][phase_name] = {
            "start_time": start
        }

    def after_callback(callback_context, **kwargs):
        end = time.time()
        start = WORKFLOW_METRICS["phases"][phase_name]["start_time"]

        duration = end - start

        WORKFLOW_METRICS["phases"][phase_name].update({
            "end_time": end,
            "duration": duration
        })

        log_end(phase_name)
        print(f"⏱️ {phase_name} took {duration:.2f}s")

        if phase_name == "PHASE 5: FINAL SYNTHESIS":
            WORKFLOW_METRICS["end_time"] = end
            WORKFLOW_METRICS["total_duration"] = end - WORKFLOW_METRICS["start_time"]
            print_execution_summary()

    return Agent(
        name=agent.name,
        model=getattr(agent, "model", None),
        instruction=getattr(agent, "instruction", None),
        description=getattr(agent, "description", None),
        tools=getattr(agent, "tools", None),
        before_agent_callback=before_callback,
        after_agent_callback=after_callback,
    )


# ==================================================
# ADVISORY STAGE (FIXED TIMING)
# ==================================================
def advisory_stage():

    def before_callback(callback_context, **kwargs):
        print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print("🟢 PHASE 4: ADVISORY SYSTEM (PARALLEL)")
        print("   ├ Scholarship Agent")
        print("   ├ Portfolio Agent")
        print("   ├ Interview Agent")
        print("   └ Job Search Agent")
        print("   └ Progression Agent")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

        # 🔥 START PHASE 4 TIMER
        start = time.time()

        WORKFLOW_METRICS["phases"]["PHASE 4: ADVISORY SYSTEM"] = {
            "start_time": start
        }

    def after_callback(callback_context, **kwargs):
        end = time.time()
        start = WORKFLOW_METRICS["phases"]["PHASE 4: ADVISORY SYSTEM"]["start_time"]

        duration = end - start

        WORKFLOW_METRICS["phases"]["PHASE 4: ADVISORY SYSTEM"].update({
            "end_time": end,
            "duration": duration
        })

        print("✅ COMPLETED: PHASE 4: ADVISORY SYSTEM")
        print(f"⏱️ PHASE 4: ADVISORY SYSTEM took {duration:.2f}s")

    return ParallelAgent(
        name="advisory_fanout",
        description="Runs advisory agents in parallel",
        sub_agents=[
            scholarship_agent,
            portfolio_agent,
            interview_agent,
            job_agent,
            progression_agent,
        ],
        before_agent_callback=before_callback,
        after_agent_callback=after_callback,
    )


# ==================================================
# ROOT PIPELINE
# ==================================================
root_agent = SequentialAgent(
    name="pathfinder_orchestrator",
    description="End-to-end AI career pathfinder system",
    sub_agents=[
        wrap_with_phase(discovery_agent, "PHASE 1: DISCOVERY"),
        wrap_with_phase(skills_agent, "PHASE 2: SKILLS ANALYSIS"),
        wrap_with_phase(roadmap_agent, "PHASE 3: ROADMAP BUILDING"),

        advisory_stage(),

        wrap_with_phase(synthesizer := Agent(
            name="synthesizer",
            model=REASONING_MODEL,
            description="Final synthesis agent",
            instruction="""
            Combine all outputs into final career plan.
            Profile: {user_profile?}
            Skills: {skill_assessment?}
            Roadmap: {roadmap?}
            Scholarships: {scholarships?}
            Portfolio: {portfolio_plan?}
            Interview: {interview_prep?}
            Job Opportunities: {job_search?}
            Career Progression: {career_progression?}
            """,
            after_agent_callback=create_save_output_callback("final_plan"),
        ), "PHASE 5: FINAL SYNTHESIS"),
    ],
)