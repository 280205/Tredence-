"""
FastAPI application for the workflow engine.
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any

from app.models import (
    CreateGraphRequest, CreateGraphResponse,
    RunGraphRequest, RunGraphResponse,
    GetStateResponse
)
from app.workflow_engine import WorkflowGraph, Node, Edge, NodeType
from app.storage import graph_store, run_store
from app.tool_registry import tool_registry


app = FastAPI(
    title="Workflow Engine API",
    description="A minimal workflow/graph engine similar to LangGraph",
    version="1.0.0"
)


@app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "message": "Workflow Engine API",
        "version": "1.0.0",
        "endpoints": {
            "create_graph": "POST /graph/create",
            "run_graph": "POST /graph/run",
            "get_state": "GET /graph/state/{run_id}",
            "list_graphs": "GET /graph/list",
            "list_tools": "GET /tools/list"
        }
    }


@app.post("/graph/create", response_model=CreateGraphResponse)
def create_graph(request: CreateGraphRequest):
    """
    Create a new workflow graph.
    
    Define nodes and edges to create a workflow. Each node can call a registered
    tool function. Edges define the flow between nodes and can include conditions
    for branching.
    """
    try:
        # Create a new workflow graph
        graph = WorkflowGraph()
        
        # Add nodes
        for node_def in request.nodes:
            node = Node(
                name=node_def.name,
                type=NodeType(node_def.type),
                function=node_def.function,
                condition=node_def.condition,
                loop_condition=node_def.loop_condition,
                max_iterations=node_def.max_iterations
            )
            graph.add_node(node)
            
            # Register tool from registry
            if node.function and node.function in tool_registry.list_tools():
                graph.register_tool(node.function, tool_registry.get(node.function))
        
        # Add edges
        for edge_def in request.edges:
            edge = Edge(
                from_node=edge_def.from_node,
                to_node=edge_def.to_node,
                condition=edge_def.condition
            )
            graph.add_edge(edge)
        
        # Set start node
        if request.start_node:
            graph.set_start_node(request.start_node)
        
        # Save the graph
        graph_id = graph_store.save_graph(graph)
        
        return CreateGraphResponse(
            graph_id=graph_id,
            message=f"Graph created successfully with {len(request.nodes)} nodes and {len(request.edges)} edges"
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/graph/run", response_model=RunGraphResponse)
def run_graph(request: RunGraphRequest):
    """
    Execute a workflow graph.
    
    Provide a graph_id and initial state. The workflow will execute from the start
    node, following edges and evaluating conditions, until completion.
    """
    try:
        # Get the graph
        graph = graph_store.get_graph(request.graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail=f"Graph {request.graph_id} not found")
        
        # Create a run record
        run_id = run_store.create_run(request.graph_id, request.initial_state)
        
        # Update run status to running
        run_store.update_run(run_id, None, "running")
        
        try:
            # Execute the workflow
            final_state = graph.run(request.initial_state)
            
            # Update run with final state
            run_store.update_run(run_id, final_state, "completed")
            
            return RunGraphResponse(
                run_id=run_id,
                final_state=final_state.data,
                execution_log=final_state.execution_log,
                status="completed"
            )
        
        except Exception as e:
            # Mark run as failed
            run_store.update_run(run_id, None, "failed")
            raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/graph/state/{run_id}", response_model=GetStateResponse)
def get_state(run_id: str):
    """
    Get the current state of a workflow run.
    
    Returns the run information including status, current state, and timestamps.
    """
    run = run_store.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    
    return GetStateResponse(
        run_id=run["run_id"],
        graph_id=run["graph_id"],
        status=run["status"],
        current_state=run["current_state"],
        created_at=run["created_at"],
        completed_at=run["completed_at"]
    )


@app.get("/graph/list")
def list_graphs():
    """
    List all created graphs.
    
    Returns a list of graph IDs that have been created.
    """
    graphs = graph_store.list_graphs()
    return {
        "graphs": graphs,
        "count": len(graphs)
    }


@app.get("/tools/list")
def list_tools():
    """
    List all registered tools.
    
    Returns a list of tool names that can be used in workflow nodes.
    """
    tools = tool_registry.list_tools()
    return {
        "tools": tools,
        "count": len(tools)
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
