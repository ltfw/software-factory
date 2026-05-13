# state.py
from typing import TypedDict, List, Optional, Annotated
import operator

class Task(TypedDict):
    id: str
    type: str           # "backend" | "frontend" | "qa"
    title: str
    description: str
    status: str         # "pending" | "done" | "failed"
    assigned_to: str
    target_files: List[str]

class GeneratedFile(TypedDict):
    filename: str
    content: str
    agent: str

class ProjectState(TypedDict):
    req_doc: str
    project_name: str
    tasks: List[Task]
    current_task_index: int
    generated_files: List[GeneratedFile]
    qa_feedback: List[dict]
    qa_retry_count: int
    next_agent: str
    status: str
    error: Optional[str]
