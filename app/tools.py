# app/tools.py

from typing import Dict, Any

def count_function_definitions(code: str) -> int:
    """Tool: Counts the number of 'def ' keywords."""
    return code.lower().count("def ")

def calculate_mock_complexity(code: str) -> int:
    """Tool: Calculates a mock complexity score (based on lines and ifs)."""
    line_count = code.count('\n') + 1
    if_count = code.count('if ')
    return line_count + (if_count * 2)

def detect_basic_smells(code: str) -> int:
    """Tool: Detects basic code smells (e.g., 'todo' comments or print statements)."""
    todo_count = code.lower().count("todo")
    print_count = code.count("print(")
    return todo_count + print_count

# The central registry used by the engine
TOOL_REGISTRY: Dict[str, Any] = {
    "count_functions": count_function_definitions,
    "calculate_complexity": calculate_mock_complexity,
    "detect_smells": detect_basic_smells,
}