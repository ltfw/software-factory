# agents/pm_agent.py
import json, re, sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from state import ProjectState
from llm import llm_strong

def extract_text(response) -> str:
    """Handle both string and list content (thinking mode returns list)."""
    if isinstance(response.content, list):
        return " ".join(
            block.get("text", "") if isinstance(block, dict) else getattr(block, "text", "")
            for block in response.content
            if (isinstance(block, dict) and block.get("type") == "text")
            or (hasattr(block, "type") and block.type == "text")
        )
    return response.content

PROMPT = """
You are a senior project manager. Read the requirement doc and break it into tasks.
Respond ONLY with valid JSON, no markdown, no explanation.

{
  "project_name": "short name",
  "tasks": [
    {
      "id": "task_001",
      "type": "backend",
      "title": "short title",
      "description": "detailed description",
      "status": "pending",
      "assigned_to": "backend_agent",
      "target_files": ["app/database.py", "app/config.py"]
    }
  ]
}

Rules:
- type: "backend", "frontend", or "qa"
- assigned_to: "backend_agent", "frontend_agent", or "qa_agent"
- ALWAYS create exactly these 6 backend tasks in this order:
  1. task_001: "Setup Config and Database" → target_files: ["config.py", "database.py"]
  2. task_002: "Setup Auth" → target_files: ["auth.py"]
  3. task_003: "Define Models" → target_files: ["models.py"]
  4. task_004: "Define Schemas" → target_files: ["schemas.py"]
  5. task_005: "Implement Routers" → target_files: ["routers/employees.py", "routers/leaves.py"] (adjust based on req doc)
  6. task_006: "Setup Main App" → target_files: ["main.py"]
- Last task must always be qa type: "qa" assigned_to: "qa_agent"
- Each task ONLY generates its target_files, nothing else
"""

def pm_agent(state: ProjectState) -> ProjectState:
    print("\n[PM Agent] Analyzing requirements...")
    response = llm_strong.invoke([
        ("system", PROMPT),
        ("human", f"Requirement doc:\n\n{state['req_doc']}")
    ])
    raw = re.sub(r"```json|```", "", extract_text(response).strip()).strip()
    try:
        parsed = json.loads(raw)
        print(f"[PM Agent] Project: {parsed['project_name']}")
        for t in parsed['tasks']:
            print(f"  - [{t['type'].upper()}] {t['title']}")
        return {**state, "project_name": parsed["project_name"],
                "tasks": parsed["tasks"], "next_agent": "backend", "status": "pm_done"}
    except json.JSONDecodeError as e:
        return {**state, "next_agent": "done", "status": "failed", "error": str(e)}

time.sleep(2)
