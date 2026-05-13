# agents/backend_agent.py
import json, re, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from state import ProjectState, GeneratedFile
from llm import llm_fast
from tools.file_writer import write_file, read_file, list_files

PROMPT = """
You are a senior backend developer. Generate production-quality FastAPI + PostgreSQL code.
Respond ONLY with valid JSON, no markdown, no explanation.

{
  "files": [
    { "filename": "path/to/file.py", "content": "full file content" }
  ],
  "summary": "brief summary"
}

Rules:
- Complete, runnable code
- Pydantic v2 (use model_dump, field_validator, from_attributes)
- SQLAlchemy for DB, use env vars for credentials
- Proper error handling
"""

def extract_text(response) -> str:
    if isinstance(response.content, list):
        return " ".join(
            block.get("text", "") if isinstance(block, dict) else getattr(block, "text", "")
            for block in response.content
            if (isinstance(block, dict) and block.get("type") == "text")
            or (hasattr(block, "type") and block.type == "text")
        )
    return response.content

def backend_agent(state: ProjectState) -> ProjectState:
    tasks = [t for t in state["tasks"] if t["type"] == "backend" and t["status"] == "pending"]
    if not tasks:
        return {**state, "next_agent": "qa", "status": "backend_done"}

    project_name = state.get("project_name", "project")
    all_files = list(state.get("generated_files", []))

    for task in tasks:
        print(f"\n[Backend Agent] Building: {task['title']}")

        target_files = task.get("target_files", [])

        # Read already written files from disk for context
        existing_context = ""
        written = list_files(project_name)
        if written:
            existing_context = "\n\nAlready generated files for reference (DO NOT regenerate these):\n"
            for fname in written:
                content = read_file(project_name, fname)
                if content:
                    existing_context += f"\n--- {fname} ---\n{content}\n"

        # Retry: pass existing file content + QA issues
        feedback_context = ""
        if state.get("qa_feedback"):
            last = state["qa_feedback"][-1]
            current_files_content = ""
            for fname in target_files:
                content = read_file(project_name, fname)
                if content:
                    current_files_content += f"\n=== {fname} ===\n{content}\n"
            feedback_context = f"""
EXISTING CODE TO FIX:
{current_files_content}

FIX ONLY THESE QA ISSUES:
{json.dumps(last['issues'], indent=2)}

Return the SAME files with ONLY the issues fixed. Do not restructure.
"""

        response = llm_fast.invoke([
            ("system", PROMPT),
            ("human", f"""
Project: {project_name}
Task: {task['title']}
Description: {task['description']}

You MUST generate ONLY these files: {target_files}
Do NOT generate any other files.
{existing_context}
{feedback_context}
""")
        ])

        raw = re.sub(r"```json|```", "", extract_text(response).strip()).strip()
        try:
            parsed = json.loads(raw)
            for f in parsed["files"]:
                if f["filename"] not in target_files:
                    print(f"  [Backend Agent] Skipping unexpected file: {f['filename']}")
                    continue

                # Write to disk immediately
                write_file(project_name, f["filename"], f["content"])

                # Update in-memory state
                all_files = [x for x in all_files if x["filename"] != f["filename"]]
                all_files.append({
                    "filename": f["filename"],
                    "content": f["content"],
                    "agent": "backend_agent"
                })

            task["status"] = "done"
            print(f"[Backend Agent] Done: {parsed.get('summary', '')}")
        except json.JSONDecodeError as e:
            print(f"[Backend Agent] JSON error: {e}")
            task["status"] = "failed"

    return {**state, "tasks": state["tasks"], "generated_files": all_files, "next_agent": "qa", "status": "backend_done"}
