"""
Code Review Mini-Agent Sample Workflow

Workflow steps:
1. Extract functions from code
2. Check complexity
3. Detect issues/smells
4. Suggest improvements
5. Loop until quality_score >= threshold
"""

from typing import Dict, Any, Callable


def extract_functions(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    """Extract functions from code."""
    code = state.get("code", "")
    
    # Simple function extraction (count function definitions)
    function_count = code.count("def ")
    
    # Extract function names (simplified)
    functions = []
    lines = code.split("\n")
    for line in lines:
        if line.strip().startswith("def "):
            func_name = line.strip().split("def ")[1].split("(")[0]
            functions.append(func_name)
    
    state["functions"] = functions
    state["function_count"] = function_count
    state["extracted"] = True
    
    return state


def check_complexity(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    """Check complexity of extracted functions."""
    code = state.get("code", "")
    functions = state.get("functions", [])
    
    # Simple complexity calculation (lines per function)
    lines = code.split("\n")
    total_lines = len([l for l in lines if l.strip()])
    
    avg_complexity = total_lines / max(len(functions), 1)
    
    # Calculate complexity score (lower is better)
    complexity_score = min(avg_complexity / 50, 1.0)  # Normalize to 0-1
    
    state["complexity_score"] = complexity_score
    state["avg_complexity"] = avg_complexity
    state["complexity_checked"] = True
    
    return state


def detect_issues(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    """Detect code smells and issues."""
    code = state.get("code", "")
    issues = []
    
    # Simple smell detection
    lines = code.split("\n")
    
    # Check for long lines
    for i, line in enumerate(lines):
        if len(line) > 100:
            issues.append({
                "type": "long_line",
                "line": i + 1,
                "message": f"Line {i+1} exceeds 100 characters"
            })
    
    # Check for nested functions (simplified)
    nesting_level = 0
    max_nesting = 0
    for line in lines:
        if "def " in line:
            nesting_level += 1
            max_nesting = max(max_nesting, nesting_level)
        if line.strip().startswith("return") or line.strip().startswith("pass"):
            if nesting_level > 0:
                nesting_level -= 1
    
    if max_nesting > 3:
        issues.append({
            "type": "deep_nesting",
            "message": f"Maximum nesting level is {max_nesting}"
        })
    
    # Check for missing docstrings
    if not code.strip().startswith('"""') and not code.strip().startswith("'''"):
        issues.append({
            "type": "missing_docstring",
            "message": "No module-level docstring found"
        })
    
    state["issues"] = issues
    state["issue_count"] = len(issues)
    state["issues_detected"] = True
    
    return state


def suggest_improvements(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    """Suggest improvements based on detected issues."""
    issues = state.get("issues", [])
    complexity_score = state.get("complexity_score", 1.0)
    
    suggestions = []
    
    # Generate suggestions based on issues
    for issue in issues:
        if issue["type"] == "long_line":
            suggestions.append({
                "type": "refactor",
                "message": f"Break down line {issue['line']} into multiple lines"
            })
        elif issue["type"] == "deep_nesting":
            suggestions.append({
                "type": "refactor",
                "message": "Extract nested functions to reduce complexity"
            })
        elif issue["type"] == "missing_docstring":
            suggestions.append({
                "type": "documentation",
                "message": "Add module-level docstring"
            })
    
    # Suggest based on complexity
    if complexity_score > 0.7:
        suggestions.append({
            "type": "refactor",
            "message": "Consider breaking down large functions"
        })
    
    # Calculate quality score (0-1, higher is better)
    issue_count = state.get("issue_count", 0)
    quality_score = max(0, 1.0 - (issue_count * 0.1) - complexity_score * 0.3)
    quality_score = min(1.0, quality_score)
    
    state["suggestions"] = suggestions
    state["quality_score"] = quality_score
    state["improvements_suggested"] = True
    
    return state


def apply_improvements(state: Dict[str, Any], tools: Dict[str, Callable]) -> Dict[str, Any]:
    """Apply improvements to code (simplified - just update quality score)."""
    # In a real scenario, this would modify the code
    # For this demo, we'll simulate improvement by reducing issue count
    
    current_quality = state.get("quality_score", 0.0)
    improvement_factor = 0.1
    
    # Simulate improvement
    new_quality = min(1.0, current_quality + improvement_factor)
    
    state["quality_score"] = new_quality
    state["improvements_applied"] = True
    state["iteration"] = state.get("iteration", 0) + 1
    
    return state


# Branching function: decide next node based on quality score
def quality_branch(state: Dict[str, Any]) -> str:
    """Branch based on quality score."""
    quality_score = state.get("quality_score", 0.0)
    threshold = state.get("quality_threshold", 0.7)
    
    if quality_score >= threshold:
        return "finish"
    else:
        return "suggest_improvements"  # Loop back


# Loop condition function
def quality_loop_condition(state: Dict[str, Any]) -> bool:
    """Check if loop should continue."""
    quality_score = state.get("quality_score", 0.0)
    threshold = state.get("quality_threshold", 0.7)
    
    return quality_score >= threshold


# Workflow definition
def create_code_review_workflow(engine):
    """Create and register the code review workflow."""
    
    # Define nodes
    nodes = {
        "extract": extract_functions,
        "check_complexity": check_complexity,
        "detect_issues": detect_issues,
        "suggest_improvements": suggest_improvements,
        "apply_improvements": apply_improvements,
        "finish": lambda state, tools: state  # Terminal node
    }
    
    # Define edges (execution order)
    edges = {
        "extract": "check_complexity",
        "check_complexity": "detect_issues",
        "detect_issues": "suggest_improvements",
        "suggest_improvements": "apply_improvements",
        "apply_improvements": "suggest_improvements",  # Default: loop back, overridden by branching
        "finish": None  # Terminal
    }
    
    # Define branching - decides whether to loop or finish
    branching = {
        "apply_improvements": quality_branch
    }
    
    # Define loops - loop on suggest_improvements until quality threshold is met
    # This demonstrates looping capability
    loops = {
        "suggest_improvements": {
            "condition": quality_loop_condition,
            "max_iterations": 10
        }
    }
    
    # Create graph
    graph_id = engine.create_graph(nodes, edges, branching, loops)
    
    return graph_id

