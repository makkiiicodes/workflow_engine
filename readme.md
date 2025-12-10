Workflow Engine

## Overview
This project implements a small, asynchronous workflow orchestration engine using FastAPI and Python. Its purpose is to demonstrate core backend skills: state management, API design, and asynchronous execution.

Implemented Workflow: Code Review Mini-Agent
The engine executes the required example workflow, featuring sequential steps and a conditional loop that runs the 'suggest improvements' node repeatedly until the quality_score in the shared state reaches a defined threshold (80.0).

## What the Engine Supports
The core engine logic (app/engine.py) successfully handles all assignment requirements:

State: Centralized, mutable data managed by the CodeReviewState Pydantic model.

Nodes: Execution units defined as standard Python functions that modify the State.

Edges: Defines the sequence of node transitions.

Branching/Looping: Conditional routing is implemented by checking a specific state field (state.review_complete) to decide the next node, enabling the required loop functionality.

Asynchronicity: The workflow execution is non-blocking, launched via asyncio.create_task from the API endpoint, satisfying the requirement for async handling of long-running steps.

## API Endpoints
Endpoint,Action,Purpose
POST /graph/create,Register the workflow.,"Loads the ""code_review_agent"" blueprint."
POST /graph/run,Start the job.,"Takes initial state and immediately returns a run_id, launching the workflow asynchronously."
GET /graph/state/{run_id},Monitor state.,Retrieves the current state of the running or completed workflow.

