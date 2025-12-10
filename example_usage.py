"""
Example usage of the Graph Engine API

This script demonstrates how to use the FastAPI endpoints.
Run this after starting the server with: uvicorn main:app --reload
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def example_code_review_workflow():
    """Example: Run the Code Review Mini-Agent workflow."""
    
    print("=" * 60)
    print("Code Review Mini-Agent Workflow Example")
    print("=" * 60)
    
    # Step 1: Get sample graph ID
    print("\n1. Getting sample graph ID...")
    response = requests.get(f"{BASE_URL}/graph/sample")
    if response.status_code == 200:
        data = response.json()
        graph_id = data["graph_id"]
        print(f"   Graph ID: {graph_id}")
    else:
        print(f"   Error: {response.status_code}")
        return
    
    # Step 2: Prepare initial state
    print("\n2. Preparing initial state...")
    initial_state = {
        "code": """def calculate_total(items):
    total = 0
    for item in items:
        if item['type'] == 'product':
            if item.get('discount'):
                if item['discount']['type'] == 'percentage':
                    total += item['price'] * (1 - item['discount']['value'] / 100)
                else:
                    total += item['price'] - item['discount']['value']
            else:
                total += item['price']
    return total""",
        "quality_threshold": 0.7
    }
    print(f"   Code length: {len(initial_state['code'])} characters")
    print(f"   Quality threshold: {initial_state['quality_threshold']}")
    
    # Step 3: Run the graph
    print("\n3. Running workflow...")
    run_request = {
        "graph_id": graph_id,
        "initial_state": initial_state
    }
    
    response = requests.post(
        f"{BASE_URL}/graph/run",
        json=run_request
    )
    
    if response.status_code == 200:
        result = response.json()
        run_id = result["run_id"]
        final_state = result["final_state"]
        execution_log = result["execution_log"]
        status = result["status"]
        
        print(f"   Run ID: {run_id}")
        print(f"   Status: {status}")
        print(f"\n   Execution Summary:")
        print(f"   - Nodes executed: {len(execution_log)}")
        print(f"   - Functions extracted: {final_state.get('function_count', 0)}")
        print(f"   - Issues detected: {final_state.get('issue_count', 0)}")
        print(f"   - Quality score: {final_state.get('quality_score', 0):.2f}")
        print(f"   - Iterations: {final_state.get('iteration', 0)}")
        
        print(f"\n   Execution Log (last 3 steps):")
        for log_entry in execution_log[-3:]:
            print(f"   - {log_entry['node']}: {log_entry['action']}")
        
        # Step 4: Get run state
        print("\n4. Retrieving run state...")
        response = requests.get(f"{BASE_URL}/graph/state/{run_id}")
        if response.status_code == 200:
            state_data = response.json()
            print(f"   Current state retrieved successfully")
            print(f"   Status: {state_data['status']}")
        
    else:
        print(f"   Error: {response.status_code}")
        print(f"   Response: {response.text}")


def example_list_nodes():
    """Example: List registered node functions."""
    print("\n" + "=" * 60)
    print("List Registered Nodes")
    print("=" * 60)
    
    response = requests.get(f"{BASE_URL}/nodes")
    if response.status_code == 200:
        data = response.json()
        print(f"\nRegistered nodes ({data['count']}):")
        for node in data["registered_nodes"]:
            print(f"  - {node}")
    else:
        print(f"Error: {response.status_code}")


if __name__ == "__main__":
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/")
        if response.status_code != 200:
            print("Error: Server is not running. Please start it with:")
            print("  uvicorn main:app --reload")
            exit(1)
        
        example_list_nodes()
        example_code_review_workflow()
        
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to server.")
        print("Please make sure the server is running:")
        print("  uvicorn main:app --reload")
    except Exception as e:
        print(f"Error: {e}")

