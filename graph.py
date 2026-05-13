# graph.py
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from langgraph.graph import StateGraph, END
from state import ProjectState
from agents.pm_agent import pm_agent
from agents.backend_agent import backend_agent
from agents.qa_agent import qa_agent
from tools.file_writer import clear_project, list_files

def route(state: ProjectState) -> str:
    next_agent = state.get("next_agent", "done")
    print(f"\n[Orchestrator] → {next_agent}")
    return next_agent

def setup(state: ProjectState) -> ProjectState:
    """Clear previous output after PM runs and we know the project name."""
    clear_project(state["project_name"])
    return state

def finish(state: ProjectState) -> ProjectState:
    written = list_files(state["project_name"])
    print(f"\n[Output] {len(written)} files in output/{state['project_name']}/")
    return state

# Build graph
graph = StateGraph(ProjectState)

graph.add_node("pm", pm_agent)
graph.add_node("setup", setup)
graph.add_node("backend", backend_agent)
graph.add_node("qa", qa_agent)
graph.add_node("finish", finish)

# Flow
graph.set_entry_point("pm")
graph.add_edge("pm", "setup")           # pm always goes to setup
graph.add_conditional_edges("setup", route, {"backend": "backend", "done": "finish"})
graph.add_conditional_edges("backend", route, {"qa": "qa", "done": "finish"})
graph.add_conditional_edges("qa", route, {"backend": "backend", "done": "finish"})
graph.add_edge("finish", END)

app = graph.compile()
