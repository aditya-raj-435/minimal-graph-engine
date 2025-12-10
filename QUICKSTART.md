# Quick Start Guide

Get up and running with the Minimal Graph Engine in 5 minutes!

## Installation

```bash
# Clone the repository
git clone https://github.com/aditya-raj-435/minimal-graph-engine.git
cd minimal-graph-engine

# Create virtual environment (optional but recommended)
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows PowerShell
# or
source .venv/bin/activate   # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

## Start the Server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## Test the API

### Option 1: Use Swagger UI (Recommended)
1. Open `http://localhost:8000/docs` in your browser
2. Click on `GET /graph/sample` → "Try it out" → "Execute"
3. Copy the `graph_id` from the response
4. Click on `POST /graph/run` → "Try it out"
5. Paste the `graph_id` and add initial state:
```json
{
  "graph_id": "your-graph-id-here",
  "initial_state": {
    "code": "def hello():\n    print('world')",
    "quality_threshold": 0.7
  }
}
```
6. Click "Execute" to run the workflow

### Option 2: Use the Example Script
```bash
python example_usage.py
```

### Option 3: Use PowerShell Script
```powershell
.\test_api.ps1
```

## Example Workflow

The sample workflow (Code Review Mini-Agent) demonstrates:
- ✅ Function extraction
- ✅ Complexity analysis
- ✅ Issue detection
- ✅ Improvement suggestions
- ✅ Looping until quality threshold is met
- ✅ Conditional branching

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore the API endpoints at `http://localhost:8000/docs`
- Check out `sample_workflow.py` to see how workflows are defined
- Create your own workflows using the graph engine!

