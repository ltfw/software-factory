# main.py
import os
from graph import app

REQ_DOC = """
# Leave Management System

## Features
- Employee CRUD (name, email, department, leave balance)
- Submit leave requests (start_date, end_date, type: annual/sick/unpaid, reason)
- Approve/reject leave requests
- Auto-deduct balance on approval

## Tech
- FastAPI + PostgreSQL + SQLAlchemy + Pydantic + JWT auth
"""

if __name__ == "__main__":
    print("=" * 50)
    print("  SOFTWARE FACTORY — Phase 1")
    print("=" * 50)

    final = app.invoke({
        "req_doc": REQ_DOC,
        "project_name": "",
        "tasks": [],
        "current_task_index": 0,
        "generated_files": [],
        "qa_feedback": [],
        "qa_retry_count": 0,
        "next_agent": "pm",
        "status": "starting",
        "error": None,
    })

    print("\n" + "=" * 50)
    print(f"  Project : {final['project_name']}")
    print(f"  Status  : {final['status']}")
    print(f"  Files   : {len(final['generated_files'])}")
    for f in final["generated_files"]:
        print(f"    - {f['filename']}")
