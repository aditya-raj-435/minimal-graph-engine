"""
FastAPI Application for Graph Engine

Endpoints:
- POST /graph/create - Create a graph
- POST /graph/run - Run a graph
- GET /graph/state/{run_id} - Get run state
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List, Callable
from graph_engine import GraphEngine
from sample_workflow import create_code_review_workflow
from node_registry import register_node, get_node, node_functions

app = FastAPI(title="Minimal Graph Engine API", version="1.0.0")

# Initialize graph engine
engine = GraphEngine()

# Create sample workflow on startup
sample_graph_id = None


@app.on_event("startup")
async def startup_event():
    """Initialize sample workflow on startup."""
    global sample_graph_id
    
    # Register sample workflow node functions
    from sample_workflow import (
        extract_functions, check_complexity, detect_issues,
        suggest_improvements, apply_improvements
    )
    
    register_node("extract_functions", extract_functions)
    register_node("check_complexity", check_complexity)
    register_node("detect_issues", detect_issues)
    register_node("suggest_improvements", suggest_improvements)
    register_node("apply_improvements", apply_improvements)
    register_node("noop", lambda state, tools: state)  # No-op node
    
    sample_graph_id = create_code_review_workflow(engine)
    print(f"Sample Code Review workflow created with ID: {sample_graph_id}")


# Request/Response Models
class GraphCreateRequest(BaseModel):
    """Request model for graph creation."""
    nodes: Dict[str, str]  # node_id -> function_name (for reference)
    edges: Dict[str, Optional[str]]  # node_id -> next_node_id
    branching: Optional[Dict[str, Dict[str, Any]]] = None  # node_id -> branching_config
    loops: Optional[Dict[str, Dict[str, Any]]] = None  # node_id -> loop_config


class GraphRunRequest(BaseModel):
    """Request model for graph execution."""
    graph_id: str
    initial_state: Dict[str, Any]


class GraphCreateResponse(BaseModel):
    """Response model for graph creation."""
    graph_id: str
    message: str


class GraphRunResponse(BaseModel):
    """Response model for graph execution."""
    run_id: str
    final_state: Dict[str, Any]
    execution_log: List[Dict[str, Any]]
    status: str


class GraphStateResponse(BaseModel):
    """Response model for run state."""
    run_id: str
    graph_id: str
    current_state: Dict[str, Any]
    execution_log: List[Dict[str, Any]]
    status: str
    created_at: str


@app.post("/graph/create", response_model=GraphCreateResponse)
async def create_graph(request: GraphCreateRequest):
    """
    Create a new graph definition.
    
    Request body:
    {
        "nodes": {"node1": "extract_functions", "node2": "check_complexity"},
        "edges": {"node1": "node2", "node2": null},
        "branching": {"node2": "branch_function_name"},  # optional
        "loops": {"node1": {"condition": "condition_func", "max_iterations": 10}}  # optional
    }
    
    Note: Node function names must be registered via node registry.
    Branching functions should be registered separately.
    """
    try:
        # Map node names to actual functions
        node_funcs = {}
        for node_id, func_name in request.nodes.items():
            if func_name not in node_functions:
                raise HTTPException(
                    status_code=400,
                    detail=f"Node function '{func_name}' not found. Available: {list(node_functions.keys())}"
                )
            node_funcs[node_id] = get_node(func_name)
        
        # Handle branching functions
        # For minimal implementation, branching is specified as:
        # {"node_id": {"condition_key": "key", "condition_value": value, "condition_op": ">=", "true_node": "node1", "false_node": "node2"}}
        branching_funcs = {}
        if request.branching:
            for node_id, branch_config in request.branching.items():
                if isinstance(branch_config, dict):
                    condition_key = branch_config.get("condition_key")
                    condition_value = branch_config.get("condition_value")
                    condition_op = branch_config.get("condition_op", ">=")
                    true_node = branch_config.get("true_node")
                    false_node = branch_config.get("false_node")
                    
                    if condition_key and true_node and false_node:
                        def make_branch_func(key, value, op, true_n, false_n):
                            if op == ">=":
                                return lambda state: true_n if state.get(key, 0) >= value else false_n
                            elif op == "<=":
                                return lambda state: true_n if state.get(key, 0) <= value else false_n
                            elif op == "==":
                                return lambda state: true_n if state.get(key) == value else false_n
                            elif op == ">":
                                return lambda state: true_n if state.get(key, 0) > value else false_n
                            elif op == "<":
                                return lambda state: true_n if state.get(key, 0) < value else false_n
                            else:
                                return lambda state: false_n
                        
                        branching_funcs[node_id] = make_branch_func(
                            condition_key, condition_value, condition_op, true_node, false_node
                        )
        
        # Handle loops
        loops = {}
        if request.loops:
            for node_id, loop_config in request.loops.items():
                # For minimal implementation, loops need condition functions
                # We'll create a simple condition checker
                condition_key = loop_config.get("condition_key")
                condition_value = loop_config.get("condition_value")
                condition_op = loop_config.get("condition_op", ">=")
                
                if condition_key:
                    def create_condition(key, value, op):
                        if op == ">=":
                            return lambda state: state.get(key, 0) >= value
                        elif op == "<=":
                            return lambda state: state.get(key, 0) <= value
                        elif op == "==":
                            return lambda state: state.get(key) == value
                        elif op == ">":
                            return lambda state: state.get(key, 0) > value
                        elif op == "<":
                            return lambda state: state.get(key, 0) < value
                        else:
                            return lambda state: False
                    
                    loops[node_id] = {
                        "condition": create_condition(condition_key, condition_value, condition_op),
                        "max_iterations": loop_config.get("max_iterations", 10)
                    }
        
        # Create graph
        graph_id = engine.create_graph(
            nodes=node_funcs,
            edges=request.edges,
            branching=branching_funcs if branching_funcs else None,
            loops=loops if loops else None
        )
        
        return GraphCreateResponse(
            graph_id=graph_id,
            message=f"Graph created successfully with {len(node_funcs)} nodes"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/graph/run", response_model=GraphRunResponse)
async def run_graph(request: GraphRunRequest):
    """
    Execute a graph with initial state.
    
    Example request body:
    {
        "graph_id": "<graph_id>",
        "initial_state": {
            "code": "def hello():\\n    print('world')",
            "quality_threshold": 0.7
        }
    }
    """
    try:
        result = engine.run_graph(request.graph_id, request.initial_state)
        
        return GraphRunResponse(
            run_id=result["run_id"],
            final_state=result["final_state"],
            execution_log=result["execution_log"],
            status=result["status"]
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/graph/state/{run_id}", response_model=GraphStateResponse)
async def get_run_state(run_id: str):
    """Get the current state of a workflow run."""
    try:
        state = engine.get_run_state(run_id)
        
        return GraphStateResponse(
            run_id=state["run_id"],
            graph_id=state["graph_id"],
            current_state=state["current_state"],
            execution_log=state["execution_log"],
            status=state["status"],
            created_at=state["created_at"]
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Minimal Graph Engine API",
        "endpoints": {
            "POST /graph/create": "Create a new graph",
            "POST /graph/run": "Run a graph with initial state",
            "GET /graph/state/{run_id}": "Get run state"
        },
        "sample_graph_id": sample_graph_id
    }


@app.get("/graph/sample")
async def get_sample_graph():
    """Get the sample graph ID for testing."""
    return {
        "graph_id": sample_graph_id,
        "description": "Code Review Mini-Agent workflow",
        "example_request": {
            "graph_id": sample_graph_id,
            "initial_state": {
                "code": "def hello():\n    print('world')",
                "quality_threshold": 0.7
            }
        }
    }


@app.get("/nodes")
async def list_registered_nodes():
    """List all registered node functions."""
    return {
        "registered_nodes": list(node_functions.keys()),
        "count": len(node_functions)
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "service": "Minimal Graph Engine API",
        "version": "1.0.0",
        "graphs_count": len(engine.graphs),
        "runs_count": len(engine.runs),
        "registered_nodes": len(node_functions)
    }

