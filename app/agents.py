# app/agents.py

from .models import CodeReviewState, GraphDefinition, NodeFunction
from .tools import TOOL_REGISTRY
from typing import Dict, Any

# --- Node Functions for Option A ---

def extract_and_profile(state: CodeReviewState, tools: Dict[str, Any]) -> CodeReviewState:
    """Node 1: Sets initial metrics and iteration count."""
    func_count = tools["count_functions"](state.code)
    state.review_iteration += 1
    state.quality_score -= (func_count * 2) 
    state.issue_count = tools["detect_smells"](state.code) # Initial issue count
    return state

def check_complexity_node(state: CodeReviewState, tools: Dict[str, Any]) -> CodeReviewState:
    """Node 2: Calculates complexity and updates the score."""
    complexity = tools["calculate_complexity"](state.code)
    state.complexity_score = complexity
    
    complexity_penalty = min(20, complexity // 5) 
    state.quality_score -= complexity_penalty
    return state

def detect_basic_issues_node(state: CodeReviewState, tools: Dict[str, Any]) -> CodeReviewState:
    """Node 3: Updates score based on issue count."""
    # Issue count was already set in Node 1 for simplicity, 
    # but could be run again here.
    issue_penalty = state.issue_count * 5
    state.quality_score -= issue_penalty
    return state

def suggest_improvements_node(state: CodeReviewState, tools: Dict[str, Any]) -> CodeReviewState:
    """Node 4: Simulates improvement and checks loop condition."""
    # Simulate fixing one issue and increasing quality score
    if state.issue_count > 0:
        state.issue_count -= 1
        state.quality_score += 10.0
    else:
        state.quality_score += 5.0

    # Check the loop condition (quality score threshold)
    if state.quality_score >= 80.0:
        state.review_complete = True
        
    return state

def finalize_report(state: CodeReviewState, tools: Dict[str, Any]) -> CodeReviewState:
    """Node 5: Finalization."""
    state.quality_score = round(state.quality_score, 2)
    return state

# --- The Graph Definition ---
CODE_REVIEW_GRAPH = GraphDefinition(
    nodes={
        "start": extract_and_profile,
        "check_complexity": check_complexity_node,
        "detect_issues": detect_basic_issues_node,
        "suggest_improvements": suggest_improvements_node,
        "finalize": finalize_report,
    },
    # Defines the transitions
    edges={
        # Unconditional edges
        "start": "check_complexity",
        "check_complexity": "detect_issues",
        "detect_issues": "suggest_improvements",
        "finalize": "END_NODE", # Exit signal for the engine
        
        # Branching/Looping edge from 'suggest_improvements'
        # The engine must look at the state and decide the path.
        "suggest_improvements": [
            # CONDITION (based on state field name) -> NEXT NODE
            ("review_complete", "finalize"),  # If True, exit loop
            ("default", "suggest_improvements"), # Else, loop back
        ],
    },
    start_node="start"
)

# A registry to hold all available graphs
GRAPH_REGISTRY: Dict[str, GraphDefinition] = {
    "code_review_agent": CODE_REVIEW_GRAPH
}