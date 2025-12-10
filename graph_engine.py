"""
Minimal Workflow/Graph Engine

Supports:
- Nodes (Python functions that modify state)
- State management (dict-based)
- Edges (execution order)
- Branching (conditional routing)
- Looping (repeat until condition)
"""

from typing import Dict, Callable, Any, Optional, List
import uuid
from datetime import datetime


class GraphEngine:
    """Minimal graph engine for workflow execution."""
    
    def __init__(self):
        self.graphs: Dict[str, Dict] = {}
        self.runs: Dict[str, Dict] = {}
        self.tools: Dict[str, Callable] = {}
    
    def register_tool(self, name: str, func: Callable):
        """Register a tool function."""
        self.tools[name] = func
    
    def create_graph(self, nodes: Dict[str, Callable], edges: Dict[str, str], 
                     branching: Optional[Dict[str, Callable]] = None,
                     loops: Optional[Dict[str, Dict]] = None) -> str:
        """
        Create a graph definition.
        
        Args:
            nodes: Dict mapping node_id -> function
            edges: Dict mapping node_id -> next_node_id
            branching: Optional dict mapping node_id -> branching function
            loops: Optional dict mapping node_id -> {"condition": func, "max_iterations": int}
        
        Returns:
            graph_id: Unique identifier for the graph
        """
        graph_id = str(uuid.uuid4())
        
        self.graphs[graph_id] = {
            "nodes": nodes,
            "edges": edges,
            "branching": branching or {},
            "loops": loops or {},
            "created_at": datetime.now().isoformat()
        }
        
        return graph_id
    
    def run_graph(self, graph_id: str, initial_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a graph with initial state.
        
        Args:
            graph_id: Graph identifier
            initial_state: Initial state dictionary
        
        Returns:
            Dict with final_state, execution_log, and run_id
        """
        if graph_id not in self.graphs:
            raise ValueError(f"Graph {graph_id} not found")
        
        graph = self.graphs[graph_id]
        nodes = graph["nodes"]
        edges = graph["edges"]
        branching = graph["branching"]
        loops = graph["loops"]
        
        run_id = str(uuid.uuid4())
        state = initial_state.copy()
        execution_log: List[Dict[str, Any]] = []
        
        # Find start node (node with no incoming edges)
        start_node = self._find_start_node(edges, nodes)
        if not start_node:
            raise ValueError("No start node found in graph")
        
        current_node = start_node
        node_iterations: Dict[str, int] = {}
        
        while current_node:
            # Execute node
            if current_node not in nodes:
                raise ValueError(f"Node {current_node} not found in graph")
            
            node_func = nodes[current_node]
            
            try:
                # Execute node function
                state = node_func(state, self.tools)
                
                execution_log.append({
                    "node": current_node,
                    "action": "executed",
                    "timestamp": datetime.now().isoformat(),
                    "state_snapshot": state.copy()
                })
                
                # Update iteration count
                node_iterations[current_node] = node_iterations.get(current_node, 0) + 1
                
                # Check for looping AFTER execution
                if current_node in loops:
                    loop_config = loops[current_node]
                    max_iterations = loop_config.get("max_iterations", 10)
                    condition_func = loop_config.get("condition")
                    
                    iteration_count = node_iterations.get(current_node, 0)
                    
                    if iteration_count >= max_iterations:
                        execution_log.append({
                            "node": current_node,
                            "action": "loop_exceeded",
                            "message": f"Max iterations ({max_iterations}) reached"
                        })
                        # Move to next node
                        if current_node in branching:
                            branch_func = branching[current_node]
                            current_node = branch_func(state)
                        else:
                            current_node = edges.get(current_node)
                        continue
                    
                    # Check if loop condition is met (exit loop)
                    if condition_func and condition_func(state):
                        execution_log.append({
                            "node": current_node,
                            "action": "loop_exit",
                            "message": "Loop condition satisfied"
                        })
                        # Move to next node
                        if current_node in branching:
                            branch_func = branching[current_node]
                            current_node = branch_func(state)
                        else:
                            current_node = edges.get(current_node)
                        continue
                    else:
                        # Loop condition not met, continue looping
                        # The edge should point back to this node or the loop start
                        loop_target = edges.get(current_node, current_node)
                        current_node = loop_target
                        continue
                
                # Check for branching (only if not in a loop)
                if current_node in branching:
                    branch_func = branching[current_node]
                    next_node = branch_func(state)
                    current_node = next_node
                else:
                    # Use edge to determine next node
                    current_node = edges.get(current_node)
                
            except Exception as e:
                execution_log.append({
                    "node": current_node,
                    "action": "error",
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                })
                break
        
        # Store run information
        self.runs[run_id] = {
            "graph_id": graph_id,
            "initial_state": initial_state,
            "final_state": state,
            "execution_log": execution_log,
            "status": "completed" if execution_log[-1]["action"] != "error" else "failed",
            "created_at": datetime.now().isoformat()
        }
        
        return {
            "run_id": run_id,
            "final_state": state,
            "execution_log": execution_log,
            "status": self.runs[run_id]["status"]
        }
    
    def get_run_state(self, run_id: str) -> Dict[str, Any]:
        """Get the current state of a workflow run."""
        if run_id not in self.runs:
            raise ValueError(f"Run {run_id} not found")
        
        run = self.runs[run_id]
        return {
            "run_id": run_id,
            "graph_id": run["graph_id"],
            "current_state": run["final_state"],
            "execution_log": run["execution_log"],
            "status": run["status"],
            "created_at": run["created_at"]
        }
    
    def _find_start_node(self, edges: Dict[str, str], nodes: Dict[str, Callable]) -> Optional[str]:
        """Find the start node (node with no incoming edges)."""
        # Get all nodes that are targets of edges
        target_nodes = set(edges.values())
        
        # Find nodes that are not targets
        start_nodes = [node for node in nodes.keys() if node not in target_nodes]
        
        if len(start_nodes) == 1:
            return start_nodes[0]
        elif len(start_nodes) > 1:
            # If multiple, return the first one
            return start_nodes[0]
        else:
            # If no clear start node, return first node in nodes dict
            return list(nodes.keys())[0] if nodes else None

