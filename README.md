# Minimal Workflow/Graph Engine

A minimal workflow execution engine built with Python and FastAPI that supports nodes, edges, state management, branching, and looping.

## Features

### Core Engine Capabilities

- **Nodes**: Python functions that take and modify a shared state dictionary
- **State Management**: Single state object flows through all nodes in sequence
- **Edges**: Dictionary-based mapping defining execution order between nodes
- **Branching**: Conditional routing based on state values
- **Looping**: Repeat nodes until a condition is met (with max iteration limits)

### Tool Registry

- Simple dictionary-based registry for storing Python functions that can be called by nodes
- Tools are accessible to all nodes during execution

### API Endpoints

- `POST /graph/create` - Create a new graph definition
- `POST /graph/run` - Execute a graph with initial state
- `GET /graph/state/{run_id}` - Get the current state of a workflow run

## How to Run

### Prerequisites

- Python 3.8 or higher
- pip

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start the FastAPI server:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Quick Test

Run the example script to test the workflow:
```bash
# Install requests if not already installed
pip install requests

# Run the example (make sure server is running)
python example_usage.py
```

## Sample Workflow: Code Review Mini-Agent

The project includes a sample workflow that demonstrates all engine features:

**Workflow Steps:**
1. **Extract Functions** - Parse code and extract function definitions
2. **Check Complexity** - Calculate complexity metrics
3. **Detect Issues** - Identify code smells and issues
4. **Suggest Improvements** - Generate improvement suggestions
5. **Apply Improvements** - Apply fixes (simulated)
6. **Loop** - Repeat until quality score meets threshold

### Example Usage

1. Get the sample graph ID:
```bash
curl http://localhost:8000/graph/sample
```

2. Run the workflow:
```bash
curl -X POST "http://localhost:8000/graph/run" \
  -H "Content-Type: application/json" \
  -d '{
    "graph_id": "<graph_id_from_step_1>",
    "initial_state": {
      "code": "def hello():\n    print(\"world\")\n    x = 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10 + 11 + 12 + 13 + 14 + 15 + 16 + 17 + 18 + 19 + 20",
      "quality_threshold": 0.7
    }
  }'
```

3. Check run state:
```bash
curl http://localhost:8000/graph/state/<run_id>
```

## What the Engine Supports

### Nodes
- Each node is a Python function that receives `(state: dict, tools: dict)` and returns updated state
- Nodes can call registered tools from the tools dictionary
- Nodes execute sequentially based on edge definitions

### State Management
- Single shared state dictionary flows through all nodes
- State is passed by reference, allowing nodes to modify it
- State snapshots are logged at each execution step

### Edges
- Simple dictionary mapping: `{"node_a": "node_b"}` means node_a executes before node_b
- Supports linear and branching workflows

### Branching
- Conditional routing based on state values
- Branching functions receive state and return the next node ID
- Example: Route to different nodes based on quality score

### Looping
- Repeat nodes until a condition is satisfied
- Maximum iteration limits prevent infinite loops
- Loop conditions are functions that check state values

## Architecture

```
graph_engine.py      - Core engine with graph execution logic
tool_registry.py     - Simple tool registry system
sample_workflow.py   - Code Review Mini-Agent workflow example
main.py              - FastAPI application with endpoints
```

## Storage

All data is stored in memory using Python dictionaries. No database is required.

## What Would Be Improved with More Time

1. **Function Registration System**: Currently, graph creation via API requires manual function registration. A proper registry would allow dynamic graph creation.

2. **Error Handling**: More robust error handling with retry mechanisms and error recovery strategies.

3. **State Persistence**: Add optional database support (SQLite/Postgres) for persistent storage of graphs and runs.

4. **Async Execution**: Support for async node functions and parallel execution where possible.

5. **WebSocket Support**: Real-time streaming of execution logs for long-running workflows.

6. **Graph Validation**: Validate graph definitions before execution (check for cycles, unreachable nodes, etc.).

7. **Dynamic Tool Registration**: API endpoint to register tools at runtime.

8. **Workflow Templates**: Pre-built workflow templates for common use cases.

9. **State Versioning**: Track state changes with version history.

10. **Performance Optimization**: Caching, memoization, and optimization for large state objects.

11. **Testing**: Comprehensive unit tests and integration tests.

12. **Monitoring**: Metrics collection and performance monitoring.

13. **UI/Dashboard**: Web interface for visualizing workflows and monitoring execution.

14. **Background Tasks**: Support for long-running workflows with background task execution.

15. **Graph Visualization**: Visual representation of graph structure and execution flow.

## License

This is a minimal implementation for demonstration purposes.

