"""
Node Function Registry

Simple registry for node functions that can be referenced by name in graph definitions.
"""

from typing import Dict, Callable, Any

# Global node function registry
node_functions: Dict[str, Callable] = {}


def register_node(name: str, func: Callable):
    """Register a node function."""
    node_functions[name] = func


def get_node(name: str) -> Callable:
    """Get a node function by name."""
    if name not in node_functions:
        raise ValueError(f"Node function '{name}' not found in registry")
    return node_functions[name]


def list_nodes() -> list:
    """List all registered node function names."""
    return list(node_functions.keys())

