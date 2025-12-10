# app/models.py

from pydantic import BaseModel, Field
from typing import Dict, Callable, Any, List

# Type hint for a Node function (State -> State)
NodeFunction = Callable[['CodeReviewState', Dict[str, Any]], 'CodeReviewState'] 

# --- 1. Workflow State Model ---
class CodeReviewState(BaseModel):
    """The shared state that flows through the workflow."""
    code: str = Field(default="")
    
    # Metrics
    quality_score: float = Field(default=50.0)
    issue_count: int = Field(default=0)
    complexity_score: int = Field(default=0)
    
    # Control variables for the engine
    review_complete: bool = Field(default=False)
    review_iteration: int = Field(default=0)

# --- 2. Graph Definition Model ---
class GraphDefinition(BaseModel):
    """The static definition of a workflow blueprint."""
    # Maps node names (str) to their actual execution function (NodeFunction)
    nodes: Dict[str, NodeFunction]
    
    # Defines the edges and transitions. 
    # Key: current node name. Value: The next node name (for unconditional)
    # or a list of (condition_key, next_node) for branching/looping.
    edges: Dict[str, Any] 
    
    start_node: str
    
    class Config:
        # Allows NodeFunction (a callable) to be stored
        arbitrary_types_allowed = True 

# --- 3. API Input/Output Models ---
class CreateGraphInput(BaseModel):
    name: str
    # In a real system, you'd send JSON defining the flow. 
    # Here, we just use a predefined agent name.
    
class GraphOutput(BaseModel):
    graph_id: str

class RunGraphInput(BaseModel):
    graph_id: str
    initial_state: CodeReviewState
    
class RunOutput(BaseModel):
    run_id: str
    log: List[str]
    final_state: CodeReviewState