# app/engine.py

import asyncio
from typing import Dict, List, Tuple, Any
from .models import CodeReviewState, GraphDefinition
from .tools import TOOL_REGISTRY

# In-memory storage for simplicity
RUNNING_WORKFLOWS: Dict[str, CodeReviewState] = {}
EXECUTION_LOGS: Dict[str, List[str]] = {}

class WorkflowRunner:
    def __init__(self, run_id: str, graph: GraphDefinition, initial_state: CodeReviewState):
        self.run_id = run_id
        self.graph = graph
        self.state = initial_state
        self.log: List[str] = []
        # Store initial state/log globally for API access
        RUNNING_WORKFLOWS[run_id] = self.state
        EXECUTION_LOGS[run_id] = self.log

    async def _execute_node(self, node_name: str, node_func: Any) -> CodeReviewState:
        """Executes a node function safely in a thread to simulate work."""
        self.log.append(f"-> Entering Node: {node_name}")
        # Use asyncio.to_thread for blocking/sync functions
        new_state = await asyncio.to_thread(node_func, self.state, TOOL_REGISTRY)
        self.log.append(f"<- Exiting Node: {node_name} (Score: {new_state.quality_score:.1f})")
        
        # Update shared state
        self.state = new_state
        RUNNING_WORKFLOWS[self.run_id] = self.state
        return new_state

    def _determine_next_node(self, current_node: str) -> str:
        """Implements the edge, branching, and looping logic."""
        next_path = self.graph.edges.get(current_node)
        
        if next_path is None:
            return "END_NODE" # Safety exit

        if isinstance(next_path, str):
            # Unconditional Edge
            return next_path
        
        elif isinstance(next_path, list):
            # Branching/Conditional Edge
            for condition_key, target_node in next_path:
                if condition_key == "default":
                    # If all other conditions fail, take the default path
                    return target_node
                
                # Check condition against the current state
                state_value = getattr(self.state, condition_key, None)
                
                # Simple boolean branching for our loop example
                if state_value is True: 
                    return target_node
            
            return "END_NODE" # Should not happen if 'default' is included

        return "END_NODE"

    async def run(self) -> Tuple[CodeReviewState, List[str]]:
        """Main execution loop for the workflow."""
        current_node_name = self.graph.start_node
        
        while current_node_name != "END_NODE":
            # Safety check against infinite loops (optional, but good practice)
            if len(self.log) > 50:
                 self.log.append("Workflow exceeded 50 steps. Force stopping.")
                 break
            
            node_func = self.graph.nodes.get(current_node_name)
            
            if not node_func:
                self.log.append(f"Error: Node '{current_node_name}' not found.")
                break

            await self._execute_node(current_node_name, node_func)
            
            # Decide the next step
            current_node_name = self._determine_next_node(current_node_name)

        self.log.append("--- Workflow Finished ---")
        return self.state, self.log

# --- Utility Functions for API ---

def get_current_state(run_id: str) -> Tuple[CodeReviewState | None, List[str] | None]:
    """Retrieves state and log for an ongoing run."""
    return RUNNING_WORKFLOWS.get(run_id), EXECUTION_LOGS.get(run_id)

def create_and_run_workflow(graph_id: str, initial_state: CodeReviewState) -> str:
    """Sets up and starts the workflow in the background."""
    from .agents import GRAPH_REGISTRY
    import uuid
    
    graph = GRAPH_REGISTRY.get(graph_id)
    if not graph:
        raise ValueError(f"Graph ID '{graph_id}' not found.")
    
    run_id = str(uuid.uuid4())
    runner = WorkflowRunner(run_id, graph, initial_state)
    
    # Run the workflow in the background (Async execution)
    asyncio.create_task(runner.run())
    
    return run_id