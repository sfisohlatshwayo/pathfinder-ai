"""Pathfinder AI web app.

A FastAPI front end that runs the orchestrator pipeline in-process with the ADK
``Runner`` and streams progress to the browser as newline-delimited JSON. It
applies the PII filter (for logging) and the consent manager (to gate the
GitHub analysis) before kicking off the agents.

Run:
    python ui/app.py
    # then open http://localhost:8000
"""

import json
import logging
import os
import sys

# Make the project root importable when run as `python ui/app.py`.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents._common import enable_clean_logging
enable_clean_logging()

from typing import List, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

from config import DEFAULT_USER_ID
from agents.orchestrator import root_agent
from security import pii_filter
from security.consent_manager import consent_manager, ConsentScope



logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("pathfinder")

APP_NAME = "pathfinder"

app = FastAPI(title="Pathfinder AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_service = InMemorySessionService()
runner = Runner(app_name=APP_NAME, agent=root_agent, session_service=session_service)

# Human-friendly progress labels keyed by the agent that just acted.
_PROGRESS = {
    "discovery_agent": "🧭 Understanding your goals...",
    "skills_agent": "📊 Assessing your skills...",
    "roadmap_agent": "🗺️ Building your learning roadmap...",
    "scholarship_agent": "🎓 Finding scholarships & funding...",
    "portfolio_agent": "💼 Designing your portfolio...",
    "interview_agent": "🎤 Preparing interview practice...",
    "job_agent": "🔍 Searching for related jobs...",
    "progression_agent": "🪜 Mapping your long-term career path...",
    "synthesizer": "✨ Writing your Pathfinder plan...",
}


class ChatRequest(BaseModel):
    message: str
    user_id: str = DEFAULT_USER_ID
    session_id: Optional[str] = None
    # Consent scopes the user has granted for this run.
    consents: List[str] = []


@app.post("/api/chat_stream")
async def chat_stream(request: ChatRequest):
    """Run the pathfinder pipeline and stream progress + the final plan."""
    user_id = request.user_id or DEFAULT_USER_ID

    # 1. Record any consents granted for this run.
    for scope in request.consents:
        try:
            consent_manager.grant(user_id, ConsentScope(scope))
        except ValueError:
            logger.warning("Ignoring unknown consent scope: %s", scope)

    # 2. PII-safe logging: never log the raw message.
    scan = pii_filter.scan(request.message)
    if scan.has_pii:
        logger.info("Incoming message (PII redacted): %s", scan.redacted_text)
    else:
        logger.info("Incoming message: %s", request.message)

    # 3. Gate GitHub analysis on consent. If the user pasted a handle but hasn't
    #    consented, append a note so the agents skip the external lookup.
    message = request.message
    mentions_github = "github.com/" in message.lower() or "github" in message.lower()
    if mentions_github and not consent_manager.has_consent(user_id, ConsentScope.GITHUB_ANALYSIS):
        message += (
            "\n\n[system note: the user has NOT consented to GitHub analysis; "
            "do not call GitHub tools or fetch their profile]"
        )

    # 4. Ensure a session exists.
    session_id = request.session_id or f"{user_id}-session"
    session = await session_service.get_session(
        app_name=APP_NAME, user_id=user_id, session_id=session_id
    )
    if session is None:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=user_id, session_id=session_id
        )

    content = genai_types.Content(role="user", parts=[genai_types.Part(text=message)])

    async def event_generator():
        seen = set()
        final_text = ""
        try:
            async for event in runner.run_async(
                user_id=user_id, session_id=session_id, new_message=content
            ):
                author = getattr(event, "author", None)
                if author in _PROGRESS and author not in seen:
                    seen.add(author)
                    yield json.dumps({"type": "progress", "text": _PROGRESS[author]}) + "\n"

                if author == "synthesizer" and event.content and event.content.parts:
                    text = event.content.parts[0].text
                    if text:
                        final_text += text
            yield json.dumps({"type": "result", "text": final_text.strip()}) + "\n"
        except Exception as exc:  # surface errors to the UI instead of hanging
            logger.exception("Pipeline failed")
            yield json.dumps({"type": "error", "text": f"Something went wrong: {exc}"}) + "\n"

    return StreamingResponse(event_generator(), media_type="application/x-ndjson")


@app.get("/", response_class=HTMLResponse)
async def index():
    return _INDEX_HTML


_INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate" />
<title>Pathfinder AI</title>
<style>
  :root { --bg:#0f172a; --card:#1e293b; --accent:#10b981; --text:#e2e8f0; --muted:#94a3b8; }
  * { box-sizing: border-box; }
  body { margin:0; font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
         background: radial-gradient(1200px 600px at 50% -10%, #1e293b, var(--bg)); color: var(--text); }
  .wrap { max-width: 820px; margin: 0 auto; padding: 48px 20px 80px; }
  h1 { font-size: 2.4rem; margin: 0 0 8px; }
  .sub { color: var(--muted); font-size: 1.05rem; margin-bottom: 28px; }
  form { display:flex; gap:10px; flex-wrap:wrap; }
  input[type=text] { flex:1 1 320px; padding:14px 16px; border-radius:10px; border:1px solid #334155;
         background:#0b1220; color:var(--text); font-size:1rem; }
  button { padding:14px 22px; border:0; border-radius:10px; background:var(--accent); color:#06283d;
         font-weight:700; font-size:1rem; cursor:pointer; }
  button:disabled { opacity:.6; cursor:default; }
  .consent { margin:14px 0 0; color:var(--muted); font-size:.9rem; display:flex; align-items:center; gap:8px; }
  .progress { margin-top:26px; padding:18px; background:var(--card); border-radius:12px; display:none; }
  .progress.show { display:block; }
  .status { font-size:1.05rem; }
  .dot { display:inline-block; width:10px; height:10px; border-radius:50%; background:var(--accent);
         margin-right:8px; animation:pulse 1s infinite; }
  @keyframes pulse { 0%,100%{opacity:.3} 50%{opacity:1} }
  .result { margin-top:26px; padding:24px; background:var(--card); border-radius:12px; display:none;
         white-space:pre-wrap; line-height:1.55; }
  .result.show { display:block; }
  .result h1,.result h2 { color:var(--accent); }
  .hint { color:var(--muted); font-size:.85rem; margin-top:10px; }
</style>
</head>
<body>
  <div class="wrap">
    <h1>🧭 Pathfinder AI</h1>
    <div class="sub">Define your career goals and our agent squad will build your personalized path to success.</div>
    <form id="form">
      <input id="msg" type="text" autocomplete="off" required
        placeholder="e.g. I want to become a Senior Cloud Architect" />
      <button id="go" type="submit">Find My Path</button>
    </form>
    <label class="consent" style="display:none"><input type="checkbox" id="gh" /> Allow analyzing my public GitHub profile</label>
    <div class="hint">Your message is scanned for personal info before anything is logged.</div>

    <div class="progress" id="progress"><span class="dot"></span><span class="status" id="status">Starting...</span></div>
    <div class="result" id="result"></div>
  </div>

<script>
const form = document.getElementById('form');
const msg = document.getElementById('msg');
const go = document.getElementById('go');
const progress = document.getElementById('progress');
const status = document.getElementById('status');
const result = document.getElementById('result');
const sessionId = 'sess-' + Math.random().toString(36).slice(2);

function renderMarkdown(md) {
  // Minimal markdown -> HTML (headings, bold, list items).
  return md
    .replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/^# (.*)$/gm,'<h1>$1</h1>')
    .replace(/^## (.*)$/gm,'<h2>$1</h2>')
    .replace(/^### (.*)$/gm,'<h3>$1</h3>')
    .replace(/\\*\\*(.*?)\\*\\*/g,'<strong>$1</strong>')
    .replace(/^\\s*[-*] (.*)$/gm,'• $1');
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const text = msg.value.trim();
  if (!text) return;
  go.disabled = true; msg.disabled = true;
  result.classList.remove('show'); result.innerHTML = '';
  progress.classList.add('show'); status.textContent = 'Assembling your guide squad...';

  const consents = document.getElementById('gh').checked ? ['github_analysis'] : [];
  try {
    const resp = await fetch('/api/chat_stream', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({ message:text, session_id:sessionId, consents })
    });
    const reader = resp.body.getReader();
    const dec = new TextDecoder(); let buf='';
    while (true) {
      const {value, done} = await reader.read(); if (done) break;
      buf += dec.decode(value, {stream:true});
      const lines = buf.split('\\n'); buf = lines.pop();
      for (const line of lines) {
        if (!line.trim()) continue;
        const data = JSON.parse(line);
        if (data.type === 'progress') status.textContent = data.text;
        else if (data.type === 'result') {
          progress.classList.remove('show');
          result.innerHTML = renderMarkdown(data.text);
          result.classList.add('show');
        } else if (data.type === 'error') {
          progress.classList.remove('show');
          result.textContent = data.text; result.classList.add('show');
        }
      }
    }
  } catch (err) {
    progress.classList.remove('show');
    result.textContent = 'Something went wrong: ' + err; result.classList.add('show');
  } finally {
    go.disabled = false; msg.disabled = false;
  }
});
</script>
</body>
</html>
"""


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8080)))
