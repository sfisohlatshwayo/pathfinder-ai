"""Shared helpers for Pathfinder agents.

After an agent finishes, its final text response is written into the session
state so downstream agents can read it via ``{key}`` templating in their
instructions.
"""

import json
import logging
import os
import warnings
import time

from google.adk.agents.callback_context import CallbackContext

# def enable_clean_logging():
#     """Suppress noisy SDK logs for cleaner demo output."""

#     logging.getLogger("google_adk").setLevel(logging.WARNING)
#     logging.getLogger("httpx").setLevel(logging.WARNING)
#     logging.getLogger("google_genai").setLevel(logging.WARNING)

# =========================
# LOGGING CONFIG
# =========================
#start = time.time() 
start_time =time.strftime('%H:%M:%S')


def enable_clean_logging():
    """Suppress noisy SDK logs for cleaner demo output."""

    # Suppress ADK experimental feature warnings
    os.environ["ADK_SUPPRESS_EXPERIMENTAL_FEATURE_WARNINGS"] = "True"
    warnings.filterwarnings("ignore", category=UserWarning, message=".*EXPERIMENTAL.*")

    logging.getLogger("google_adk").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("google_genai").setLevel(logging.WARNING)


# =========================
# AGENT LIFECYCLE LOGGING
# =========================

def log_start(agent_name: str):
    print("\n" + "━" * 50)
    print(f"🟢 STARTING: {agent_name} ")
    # print(f"\n🟢 STARTING: {agent_name} @ {start_time}")
    print("━" * 50)


 


def log_end(agent_name: str):
    # print(f"\n✅ COMPLETED: {agent_name} @ {end_time}")
    print(f"✅ COMPLETED: {agent_name}\n")


def log_phase_save(agent_name: str, key: str):
    print(f"[{agent_name}] Saved output → state['{key}']")



# def create_save_output_callback(key: str):
#     """Create an ``after_agent_callback`` that saves the agent's final response
#     into ``session.state[key]``.

#     If the response looks like JSON it is parsed into a dict, otherwise the raw
#     text is stored.
#     """

#     def callback(callback_context: CallbackContext, **kwargs) -> None:
#         ctx = callback_context
#         for event in reversed(ctx.session.events):
#             if event.author == ctx.agent_name and event.content and event.content.parts:
#                 text = event.content.parts[0].text
#                 if not text:
#                     continue
#                 stripped = text.strip()
#                 if stripped.startswith("{") or stripped.startswith("["):
#                     try:
#                         ctx.state[key] = json.loads(stripped)
#                     except json.JSONDecodeError:
#                         ctx.state[key] = text
#                 else:
#                     ctx.state[key] = text
#                 print(f"[{ctx.agent_name}] Saved output to state['{key}']")
#                 return

#     return callback

# def create_save_output_callback(key: str):
#     """Save agent output into session state AND log lifecycle events."""

#     def callback(callback_context: CallbackContext, **kwargs) -> None:
#         ctx = callback_context

#         agent_name = ctx.agent_name

#         # 🟢 START LOG (this happens when callback is triggered)
#         log_start(agent_name)

#         for event in reversed(ctx.session.events):
#             if (
#                 event.author == agent_name
#                 and event.content
#                 and event.content.parts
#             ):
#                 text = event.content.parts[0].text

#                 if not text:
#                     continue

#                 stripped = text.strip()

#                 # Save JSON if possible
#                 if stripped.startswith("{") or stripped.startswith("["):
#                     try:
#                         ctx.state[key] = json.loads(stripped)
#                     except json.JSONDecodeError:
#                         ctx.state[key] = text
#                 else:
#                     ctx.state[key] = text

#                 print(f"[{agent_name}] Saved output → state['{key}']")

#                 # 🔴 END LOG
#                 log_end(agent_name)

#                 return

#     return callback

# =========================
# STATE PERSISTENCE CALLBACK
# =========================

def create_save_output_callback(key: str):
    """
    Saves agent output into session state.

    NOTE:
    This is AFTER-EXECUTION callback (agent already ran).
    """

    def callback(callback_context: CallbackContext, **kwargs) -> None:
        ctx = callback_context
        agent_name = ctx.agent_name
        # 🟢 START LOG (this happens when callback is triggered)
        #log_start(agent_name)
        for event in reversed(ctx.session.events):
            if (
                event.author == agent_name
                and event.content
                and event.content.parts
            ):
                text = event.content.parts[0].text

                if not text:
                    continue

                stripped = text.strip()

                # Save JSON if possible
                if stripped.startswith("{") or stripped.startswith("["):
                    try:
                        ctx.state[key] = json.loads(stripped)
                    except json.JSONDecodeError:
                        ctx.state[key] = text
                else:
                    ctx.state[key] = text

                # logging (AFTER execution is correct here)
                #log_phase_save(agent_name, key)
                #log_end(agent_name)

                return

    return callback