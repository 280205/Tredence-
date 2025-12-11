"""
Test script for the workflow engine.
Run this to verify the installation and basic functionality.
"""

import sys


def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    try:
        from app.workflow_engine import WorkflowGraph, Node, Edge, WorkflowState, NodeType
        from app.tool_registry import tool_registry
        from app.storage import graph_store, run_store
        from app.models import CreateGraphRequest, RunGraphRequest
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False


def test_workflow_engine():
    """Test basic workflow engine functionality"""
    print("\nTesting workflow engine...")
    try:
        from app.workflow_engine import WorkflowGraph, Node, Edge, WorkflowState, NodeType
        
        # Create a simple graph
        graph = WorkflowGraph()
        
        # Add a test node
        def test_func(state: WorkflowState):
            return {"result": "success"}
        
        graph.register_tool("test_func", test_func)
        node = Node(name="test", type=NodeType.STANDARD, function="test_func")
        graph.add_node(node)
        
        # Run the graph
        result = graph.run({"input": "test"})
        
        assert result.get("result") == "success", "Workflow execution failed"
        assert len(result.execution_log) > 0, "No execution log generated"
        
        print("✓ Workflow engine working correctly")
        return True
    except Exception as e:
        print(f"✗ Workflow engine test failed: {e}")
        return False


def test_tool_registry():
    """Test tool registry functionality"""
    print("\nTesting tool registry...")
    try:
        from app.tool_registry import tool_registry
        
        # Check default tools are registered
        tools = tool_registry.list_tools()
        expected_tools = ["extract_functions", "check_complexity", "detect_issues", "suggest_improvements"]
        
        for tool in expected_tools:
            assert tool in tools, f"Tool {tool} not registered"
        
        print(f"✓ Tool registry working correctly ({len(tools)} tools registered)")
        return True
    except Exception as e:
        print(f"✗ Tool registry test failed: {e}")
        return False


def test_storage():
    """Test storage functionality"""
    print("\nTesting storage...")
    try:
        from app.storage import graph_store, run_store
        from app.workflow_engine import WorkflowGraph
        
        # Test graph store
        graph = WorkflowGraph()
        graph_id = graph_store.save_graph(graph)
        retrieved = graph_store.get_graph(graph_id)
        assert retrieved is not None, "Graph not stored/retrieved correctly"
        
        # Test run store
        run_id = run_store.create_run(graph_id, {"test": "data"})
        run = run_store.get_run(run_id)
        assert run is not None, "Run not stored/retrieved correctly"
        assert run["status"] == "pending", "Run status incorrect"
        
        print("✓ Storage working correctly")
        return True
    except Exception as e:
        print(f"✗ Storage test failed: {e}")
        return False


def test_api_models():
    """Test Pydantic models"""
    print("\nTesting API models...")
    try:
        from app.models import CreateGraphRequest, NodeDefinition, EdgeDefinition
        
        # Test model validation
        node = NodeDefinition(name="test", type="standard", function="test_func")
        edge = EdgeDefinition(from_node="test1", to_node="test2")
        
        request = CreateGraphRequest(
            nodes=[node],
            edges=[edge],
            start_node="test"
        )
        
        assert request.nodes[0].name == "test", "Model validation failed"
        
        print("✓ API models working correctly")
        return True
    except Exception as e:
        print(f"✗ API models test failed: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Workflow Engine - Test Suite")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_workflow_engine,
        test_tool_registry,
        test_storage,
        test_api_models
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 60)
    print("Test Results")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("\nAll tests passed! The workflow engine is ready to use.")
        print("\nNext steps:")
        print("1. Start the server: python -m uvicorn app.main:app --reload")
        print("2. Run the demo: python example_workflow.py")
        return 0
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
