# app/main.py

from fastapi import FastAPI, HTTPException
from .models import CreateGraphInput, GraphOutput, RunGraphInput, RunOutput, CodeReviewState
from .engine import get_current_state, create_and_run_workflow, RUNNING_WORKFLOWS
from .agents import GRAPH_REGISTRY
import asyncio

app = FastAPI(title="AI Engineering Workflow Engine")

@app.post("/graph/create", response_model=GraphOutput)
async def create_graph(input: CreateGraphInput):
    """
    Creates a new workflow graph. For this simple implementation, 
    we just return the ID of a pre-registered graph.
    """
    if input.name not in GRAPH_REGISTRY:
        raise HTTPException(status_code=404, detail="Predefined graph not found.")
        
    return GraphOutput(graph_id=input.name)

@app.post("/graph/run", response_model=RunOutput)
async def run_graph(input: RunGraphInput):
    """
    Starts a workflow run in the background. Returns the run ID.
    The final state and log will be available via the GET endpoint after execution.
    """
    try:
        run_id = create_and_run_workflow(input.graph_id, input.initial_state)
        # Note: We return the current (initial) state immediately. 
        # The full run output is retrieved later.
        return RunOutput(
            run_id=run_id,
            log=["Workflow started in background..."],
            final_state=input.initial_state
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/graph/state/{run_id}")
async def get_graph_state(run_id: str) -> CodeReviewState:
    """
    Returns the current state of an ongoing or completed workflow.
    """
    state, log = get_current_state(run_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Run ID not found.")

    # Return the entire state object
    return state