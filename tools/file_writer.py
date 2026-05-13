# tools/file_writer.py
import os

OUTPUT_BASE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")

def write_file(project_name: str, filename: str, content: str) -> str:
    """Write a file to the project output directory immediately."""
    filepath = os.path.join(OUTPUT_BASE, project_name, filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w") as f:
        f.write(content)
    print(f"  [FileWriter] Written: {filename}")
    return filepath

def read_file(project_name: str, filename: str) -> str | None:
    """Read a file from the project output directory."""
    filepath = os.path.join(OUTPUT_BASE, project_name, filename)
    if not os.path.exists(filepath):
        return None
    with open(filepath, "r") as f:
        return f.read()

def list_files(project_name: str) -> list[str]:
    """List all files written so far for a project."""
    project_dir = os.path.join(OUTPUT_BASE, project_name)
    if not os.path.exists(project_dir):
        return []
    result = []
    for root, _, files in os.walk(project_dir):
        for file in files:
            full = os.path.join(root, file)
            relative = os.path.relpath(full, project_dir)
            result.append(relative)
    return result

def clear_project(project_name: str):
    """Clear all files for a project (called at start of each run)."""
    import shutil
    project_dir = os.path.join(OUTPUT_BASE, project_name)
    if os.path.exists(project_dir):
        shutil.rmtree(project_dir)
        print(f"  [FileWriter] Cleared previous output for: {project_name}")
