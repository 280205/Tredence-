"""
Advanced Examples - Demonstrates all workflow engine capabilities

This file shows examples of:
1. Sequential workflows
2. Conditional branching
3. Looping with conditions
4. Complex multi-path workflows
5. Custom tool creation
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def example_1_sequential():
    """Example 1: Simple sequential workflow"""
    print("\n" + "=" * 70)
    print("EXAMPLE 1: Sequential Workflow")
    print("=" * 70)
    
    workflow = {
        "nodes": [
            {"name": "extract", "type": "standard", "function": "extract_functions"},
            {"name": "analyze", "type": "standard", "function": "check_complexity"},
            {"name": "detect", "type": "standard", "function": "detect_issues"}
        ],
        "edges": [
            {"from_node": "extract", "to_node": "analyze"},
            {"from_node": "analyze", "to_node": "detect"}
        ],
        "start_node": "extract"
    }
    
    # Create graph
    response = requests.post(f"{BASE_URL}/graph/create", json=workflow)
    graph_id = response.json()["graph_id"]
    print(f"✓ Created sequential workflow: {graph_id}")
    
    # Run workflow
    code = """
def add(a, b):
    return a + b

def multiply(a, b):
    return a * b
"""
    
    run_response = requests.post(
        f"{BASE_URL}/graph/run",
        json={"graph_id": graph_id, "initial_state": {"code": code}}
    )
    
    result = run_response.json()
    print(f"✓ Workflow completed")
    print(f"  Functions found: {result['final_state']['function_count']}")
    print(f"  Complexity: {result['final_state']['complexity_score']}")
    print(f"  Issues: {result['final_state']['issue_count']}")


def example_2_branching():
    """Example 2: Conditional branching based on complexity"""
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Conditional Branching")
    print("=" * 70)
    
    workflow = {
        "nodes": [
            {"name": "check", "type": "standard", "function": "check_complexity"},
            {"name": "simple", "type": "standard", "function": "extract_functions"},
            {"name": "complex", "type": "standard", "function": "detect_issues"}
        ],
        "edges": [
            {"from_node": "check", "to_node": "simple", "condition": "complexity_score < 50"},
            {"from_node": "check", "to_node": "complex", "condition": "complexity_score >= 50"}
        ],
        "start_node": "check"
    }
    
    # Create graph
    response = requests.post(f"{BASE_URL}/graph/create", json=workflow)
    graph_id = response.json()["graph_id"]
    print(f"✓ Created branching workflow: {graph_id}")
    
    # Test with simple code
    simple_code = "def hello():\n    print('Hello')"
    
    run_response = requests.post(
        f"{BASE_URL}/graph/run",
        json={"graph_id": graph_id, "initial_state": {"code": simple_code}}
    )
    
    result = run_response.json()
    print(f"\nSimple code result:")
    print(f"  Complexity: {result['final_state']['complexity_score']}")
    print(f"  Path taken: check → simple")
    
    # Test with complex code
    complex_code = """
def process(data):
    result = []
    for item in data:
        if item['type'] == 'A':
            for sub in item['children']:
                if sub['active']:
                    for detail in sub['details']:
                        result.append(detail)
    return result
"""
    
    run_response = requests.post(
        f"{BASE_URL}/graph/run",
        json={"graph_id": graph_id, "initial_state": {"code": complex_code}}
    )
    
    result = run_response.json()
    print(f"\nComplex code result:")
    print(f"  Complexity: {result['final_state']['complexity_score']}")
    print(f"  Path taken: check → complex")


def example_3_looping():
    """Example 3: Loop until quality threshold is met"""
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Looping Until Condition")
    print("=" * 70)
    
    workflow = {
        "nodes": [
            {
                "name": "improve",
                "type": "loop",
                "function": "suggest_improvements",
                "loop_condition": "quality_score >= 80",
                "max_iterations": 3
            }
        ],
        "edges": [],
        "start_node": "improve"
    }
    
    # Create graph
    response = requests.post(f"{BASE_URL}/graph/create", json=workflow)
    graph_id = response.json()["graph_id"]
    print(f"✓ Created looping workflow: {graph_id}")
    
    # Prepare initial state with low quality
    initial_state = {
        "code": "def x(): pass",
        "complexity_score": 90,  # High complexity = low quality
        "issue_count": 5,
        "issues": ["Issue 1", "Issue 2", "Issue 3", "Issue 4", "Issue 5"],
        "quality_threshold": 80
    }
    
    run_response = requests.post(
        f"{BASE_URL}/graph/run",
        json={"graph_id": graph_id, "initial_state": initial_state}
    )
    
    result = run_response.json()
    print(f"\nLoop result:")
    print(f"  Initial quality: Low (due to high complexity and issues)")
    print(f"  Final quality score: {result['final_state']['quality_score']}")
    print(f"  Iterations: {result['final_state']['iteration_counts'].get('improve', 0)}")
    print(f"  Suggestions generated: {len(result['final_state']['suggestions'])}")


def example_4_complete_review():
    """Example 4: Complete code review workflow with all features"""
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Complete Code Review Workflow")
    print("=" * 70)
    
    workflow = {
        "nodes": [
            {"name": "extract", "type": "standard", "function": "extract_functions"},
            {"name": "analyze", "type": "standard", "function": "check_complexity"},
            {"name": "check_simple", "type": "standard", "function": "detect_issues"},
            {"name": "check_complex", "type": "standard", "function": "detect_issues"},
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
            {"from_node": "analyze", "to_node": "check_simple", "condition": "complexity_score < 60"},
            {"from_node": "analyze", "to_node": "check_complex", "condition": "complexity_score >= 60"},
            {"from_node": "check_simple", "to_node": "improve"},
            {"from_node": "check_complex", "to_node": "improve"}
        ],
        "start_node": "extract"
    }
    
    # Create graph
    response = requests.post(f"{BASE_URL}/graph/create", json=workflow)
    graph_id = response.json()["graph_id"]
    print(f"✓ Created complete workflow: {graph_id}")
    
    # Test code
    test_code = """
def calculate_score(data):
    total = 0
    count = 0
    for item in data:
        if item.get('value'):
            total += item['value']
            count += 1
    return total / count if count > 0 else 0

def process_items(items):
    results = []
    for item in items:
        score = calculate_score(item.get('data', []))
        if score > 50:
            results.append({'item': item['name'], 'score': score})
    return results

def main():
    items = load_data()
    results = process_items(items)
    save_results(results)
"""
    
    run_response = requests.post(
        f"{BASE_URL}/graph/run",
        json={
            "graph_id": graph_id,
            "initial_state": {
                "code": test_code,
                "quality_threshold": 70
            }
        }
    )
    
    result = run_response.json()
    print(f"\nComplete review result:")
    print(f"  Functions: {result['final_state']['function_count']}")
    print(f"  Complexity: {result['final_state']['complexity_score']}")
    print(f"  Issues: {result['final_state']['issue_count']}")
    print(f"  Quality: {result['final_state']['quality_score']}")
    
    # Show execution path
    print(f"\nExecution path:")
    for log in result['execution_log']:
        if "Executing node:" in log or "Transitioning" in log or "Loop" in log:
            print(f"  {log}")


def example_5_state_tracking():
    """Example 5: Demonstrate state tracking across workflow"""
    print("\n" + "=" * 70)
    print("EXAMPLE 5: State Tracking")
    print("=" * 70)
    
    workflow = {
        "nodes": [
            {"name": "extract", "type": "standard", "function": "extract_functions"},
            {"name": "analyze", "type": "standard", "function": "check_complexity"}
        ],
        "edges": [
            {"from_node": "extract", "to_node": "analyze"}
        ],
        "start_node": "extract"
    }
    
    # Create graph
    response = requests.post(f"{BASE_URL}/graph/create", json=workflow)
    graph_id = response.json()["graph_id"]
    
    # Run workflow
    code = "def test(): return True"
    run_response = requests.post(
        f"{BASE_URL}/graph/run",
        json={"graph_id": graph_id, "initial_state": {"code": code, "custom_field": "test_value"}}
    )
    
    result = run_response.json()
    run_id = result['run_id']
    
    print(f"✓ Workflow run ID: {run_id}")
    
    # Query state
    state_response = requests.get(f"{BASE_URL}/graph/state/{run_id}")
    state = state_response.json()
    
    print(f"\nState information:")
    print(f"  Status: {state['status']}")
    print(f"  Created: {state['created_at']}")
    print(f"  Completed: {state['completed_at']}")
    print(f"\n  State evolution:")
    print(f"    Initial: code + custom_field")
    print(f"    After extract: + function_count + functions")
    print(f"    After analyze: + complexity_score + line_count")
    
    # Show final state keys
    if state['current_state']:
        print(f"\n  Final state keys: {list(state['current_state']['data'].keys())}")


def main():
    """Run all examples"""
    print("=" * 70)
    print("WORKFLOW ENGINE - ADVANCED EXAMPLES")
    print("=" * 70)
    print("\nThis script demonstrates all capabilities of the workflow engine:")
    print("  1. Sequential workflows")
    print("  2. Conditional branching")
    print("  3. Looping with conditions")
    print("  4. Complex multi-path workflows")
    print("  5. State tracking and management")
    
    # Check server
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("\n✗ Server is not responding")
            return
    except requests.exceptions.ConnectionError:
        print("\n✗ Cannot connect to server at http://localhost:8000")
        print("  Please start the server first: python -m uvicorn app.main:app --reload")
        return
    
    print("\n✓ Server is running\n")
    
    # Run examples
    try:
        example_1_sequential()
        example_2_branching()
        example_3_looping()
        example_4_complete_review()
        example_5_state_tracking()
        
        print("\n" + "=" * 70)
        print("All examples completed successfully!")
        print("=" * 70)
        print("\nKey takeaways:")
        print("  • Workflows can be sequential, branching, or looping")
        print("  • State flows through all nodes and accumulates data")
        print("  • Conditions enable dynamic routing")
        print("  • Loops have safety limits to prevent infinite execution")
        print("  • All execution is logged and trackable")
        
    except Exception as e:
        print(f"\n✗ Error running examples: {e}")


if __name__ == "__main__":
    main()
