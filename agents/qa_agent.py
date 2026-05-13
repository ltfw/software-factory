# agents/qa_agent.py
import json, re, sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from state import ProjectState
from llm import llm_fast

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

MAX_RETRIES = 2

PROMPT = """
You are a QA engineer. Review the code and respond ONLY with valid JSON.

{
  "passed": true or false,
  "issues": [
    { "file": "filename", "severity": "critical|warning|suggestion", "message": "description" }
  ],
  "summary": "overall summary"
}

Flag: missing error handling, security issues, broken imports, incomplete code.
If no critical issues → passed: true

Ignore these known acceptable issues:
- Hardcoded SECRET_KEY with env variable fallback (acceptable for dev scaffold)
- Missing Alembic migrations (out of scope)
- Missing admin role authorization (out of scope for Phase 1)

Only fail on: broken imports, missing models/attributes, code that cannot run at all.
"""

def qa_agent(state: ProjectState) -> ProjectState:
    files = state.get("generated_files", [])
    retry_count = state.get("qa_retry_count", 0)
    print(f"\n[QA Agent] Reviewing {len(files)} file(s)... (attempt {retry_count + 1})")

    code_context = "\n\n".join([f"=== {f['filename']} ===\n{f['content']}" for f in files])

    response = llm_fast.invoke([
        ("system", PROMPT),
        ("human", f"Review this code:\n{code_context}")
    ])
    raw = re.sub(r"```json|```", "", extract_text(response).strip()).strip()
    try:
        result = json.loads(raw)
        passed = result.get("passed", False)
        print(f"[QA Agent] {'✅ PASSED' if passed else '❌ FAILED'} — {result.get('summary')}")
        for issue in result.get("issues", []):
            print(f"  [{issue['severity'].upper()}] {issue['file']}: {issue['message']}")

        qa_feedback = state.get("qa_feedback", []) + [result]

        if passed or retry_count >= MAX_RETRIES:
            next_agent = "done"
            status = "qa_passed" if passed else "qa_max_retries"
        else:
            next_agent = "backend"
            status = "qa_failed_retry"
            # Reset task statuses so backend reruns them
            for t in state["tasks"]:
                if t["type"] == "backend":
                    t["status"] = "pending"

        return {**state, "qa_feedback": qa_feedback, "qa_retry_count": retry_count + 1,
                "next_agent": next_agent, "status": status}
    except json.JSONDecodeError as e:
        return {**state, "next_agent": "done", "status": "qa_error", "error": str(e)}

time.sleep(2)
