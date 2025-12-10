"""
Simple Tool Registry

Maintains a dictionary of tools (Python functions) that can be called by nodes.
"""

from typing import Dict, Callable, Any


class ToolRegistry:
    """Simple tool registry for storing and accessing tools."""
    
    def __init__(self):
        self.tools: Dict[str, Callable] = {}
    
    def register(self, name: str, func: Callable):
        """Register a tool function."""
        self.tools[name] = func
    
    def get(self, name: str) -> Callable:
        """Get a tool by name."""
        if name not in self.tools:
            raise ValueError(f"Tool '{name}' not found")
        return self.tools[name]
    
    def list_tools(self) -> list:
        """List all registered tool names."""
        return list(self.tools.keys())


# Global tool registry instance
tool_registry = ToolRegistry()

