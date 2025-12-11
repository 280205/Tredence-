"""
Example workflow: Code Review Mini-Agent

This demonstrates how to use the workflow engine to create a code review workflow
that extracts functions, checks complexity, detects issues, and suggests improvements
until a quality threshold is met.

Workflow steps:
1. Extract functions from code
2. Check complexity metrics
3. Detect basic code issues
4. Suggest improvements (loop until quality_score >= threshold)
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"


def create_code_review_workflow():
    """Create a code review workflow graph"""
    
    workflow_definition = {
        "nodes": [
            {
                "name": "extract",
                "type": "standard",
                "function": "extract_functions"
            },
            {
                "name": "analyze",
                "type": "standard",
                "function": "check_complexity"
            },
            {
                "name": "detect",
                "type": "standard",
                "function": "detect_issues"
            },
            {
                "name": "improve",
                "type": "loop",
                "function": "suggest_improvements",
                "loop_condition": "quality_score >= 70",
                "max_iterations": 5
            }
        ],
        "edges": [
            {"from_node": "extract", "to_node": "analyze"},
            {"from_node": "analyze", "to_node": "detect"},
            {"from_node": "detect", "to_node": "improve"}
        ],
        "start_node": "extract"
    }
    
    response = requests.post(f"{BASE_URL}/graph/create", json=workflow_definition)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Workflow created successfully!")
        print(f"  Graph ID: {result['graph_id']}")
        return result['graph_id']
    else:
        print(f"✗ Failed to create workflow: {response.text}")
        return None


def run_code_review(graph_id: str, code: str, quality_threshold: int = 70):
    """Run the code review workflow on a piece of code"""
    
    initial_state = {
        "code": code,
        "quality_threshold": quality_threshold
    }
    
    run_request = {
        "graph_id": graph_id,
        "initial_state": initial_state
    }
    
    print(f"\nRunning code review workflow...")
    print(f"   Code length: {len(code)} characters")
    print(f"   Quality threshold: {quality_threshold}")
    
    response = requests.post(f"{BASE_URL}/graph/run", json=run_request)
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✓ Workflow completed successfully!")
        print(f"  Run ID: {result['run_id']}")
        print(f"  Status: {result['status']}")
        
        # Print final state
        final_state = result['final_state']
        print(f"\nResults:")
        print(f"  Functions found: {final_state.get('function_count', 0)}")
        print(f"  Function names: {', '.join(final_state.get('functions', []))}")
        print(f"  Lines of code: {final_state.get('line_count', 0)}")
        print(f"  Complexity score: {final_state.get('complexity_score', 0)}")
        print(f"  Issues found: {final_state.get('issue_count', 0)}")
        print(f"  Quality score: {final_state.get('quality_score', 0)}")
        
        # Print issues
        if final_state.get('issues'):
            print(f"\nIssues detected:")
            for issue in final_state['issues']:
                print(f"    - {issue}")
        
        # Print suggestions
        if final_state.get('suggestions'):
            print(f"\nSuggestions:")
            for suggestion in final_state['suggestions']:
                print(f"    - {suggestion}")
        
        # Print execution log
        print(f"\nExecution Log:")
        for log_entry in result['execution_log']:
            print(f"  {log_entry}")
        
        return result['run_id']
    else:
        print(f"✗ Failed to run workflow: {response.text}")
        return None


def get_workflow_state(run_id: str):
    """Get the current state of a workflow run"""
    
    response = requests.get(f"{BASE_URL}/graph/state/{run_id}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nWorkflow State:")
        print(f"  Run ID: {result['run_id']}")
        print(f"  Graph ID: {result['graph_id']}")
        print(f"  Status: {result['status']}")
        print(f"  Created at: {result['created_at']}")
        if result['completed_at']:
            print(f"  Completed at: {result['completed_at']}")
        return result
    else:
        print(f"✗ Failed to get state: {response.text}")
        return None


def list_available_tools():
    """List all available tools in the registry"""
    
    response = requests.get(f"{BASE_URL}/tools/list")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nAvailable Tools ({result['count']}):")
        for tool in result['tools']:
            print(f"  - {tool}")
        return result['tools']
    else:
        print(f"✗ Failed to list tools: {response.text}")
        return None


# Example code samples for testing
SAMPLE_CODE_1 = """
def calculate_total(items):
    total = 0
    for item in items:
        if item.get('price'):
            total += item['price']
    return total

def process_order(order):
    items = order.get('items', [])
    total = calculate_total(items)
    return {'total': total}
"""

SAMPLE_CODE_2 = """
def complex_function(data):
    result = []
    for item in data:
        if item['type'] == 'A':
            for subitem in item['children']:
                if subitem['active']:
                    for detail in subitem['details']:
                        if detail['valid']:
                            result.append(detail['value'])
    return result

def another_function(x, y, z):
    # TODO: implement this
    pass

def helper_one(a):
    return a * 2

def helper_two(b):
    return b + 1

def helper_three(c):
    return c - 1
"""


def main():
    """Main function to demonstrate the workflow engine"""
    
    print("=" * 70)
    print("Code Review Mini-Agent - Workflow Engine Demo")
    print("=" * 70)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("✗ Server is not responding correctly")
            return
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to server. Make sure it's running on port 8000")
        print("  Run: python -m uvicorn app.main:app --reload")
        return
    
    print("✓ Server is running\n")
    
    # List available tools
    list_available_tools()
    
    # Create the workflow
    print("\n" + "=" * 70)
    print("Step 1: Creating Code Review Workflow")
    print("=" * 70)
    graph_id = create_code_review_workflow()
    
    if not graph_id:
        return
    
    # Run workflow on sample code 1
    print("\n" + "=" * 70)
    print("Step 2: Running Code Review on Sample 1 (Simple Code)")
    print("=" * 70)
    run_id_1 = run_code_review(graph_id, SAMPLE_CODE_1, quality_threshold=70)
    
    # Run workflow on sample code 2
    print("\n" + "=" * 70)
    print("Step 3: Running Code Review on Sample 2 (Complex Code)")
    print("=" * 70)
    run_id_2 = run_code_review(graph_id, SAMPLE_CODE_2, quality_threshold=70)
    
    # Check state of first run
    if run_id_1:
        print("\n" + "=" * 70)
        print("Step 4: Querying State of First Run")
        print("=" * 70)
        get_workflow_state(run_id_1)
    
    print("\n" + "=" * 70)
    print("Demo completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
