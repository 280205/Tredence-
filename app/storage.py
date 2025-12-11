"""
In-memory storage for graphs and execution runs.
Can be replaced with a database in production.
"""
from typing import Dict, Optional
from app.workflow_engine import WorkflowGraph, WorkflowState
import uuid
from datetime import datetime


class GraphStore:
    """In-memory storage for workflow graphs"""
    
    def __init__(self):
        self._graphs: Dict[str, WorkflowGraph] = {}
        
    def save_graph(self, graph: WorkflowGraph) -> str:
        """Save a graph and return its ID"""
        self._graphs[graph.graph_id] = graph
        return graph.graph_id
    
    def get_graph(self, graph_id: str) -> Optional[WorkflowGraph]:
        """Retrieve a graph by ID"""
        return self._graphs.get(graph_id)
    
    def delete_graph(self, graph_id: str) -> bool:
        """Delete a graph by ID"""
        if graph_id in self._graphs:
            del self._graphs[graph_id]
            return True
        return False
    
    def list_graphs(self) -> list[str]:
        """List all graph IDs"""
        return list(self._graphs.keys())


class RunStore:
    """In-memory storage for workflow execution runs"""
    
    def __init__(self):
        self._runs: Dict[str, Dict] = {}
        
    def create_run(self, graph_id: str, initial_state: Dict) -> str:
        """Create a new run and return its ID"""
        run_id = str(uuid.uuid4())
        self._runs[run_id] = {
            "run_id": run_id,
            "graph_id": graph_id,
            "initial_state": initial_state,
            "current_state": None,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "completed_at": None
        }
        return run_id
    
    def update_run(self, run_id: str, state: WorkflowState, status: str):
        """Update a run's state and status"""
        if run_id in self._runs:
            self._runs[run_id]["current_state"] = state.model_dump()
            self._runs[run_id]["status"] = status
            if status in ["completed", "failed"]:
                self._runs[run_id]["completed_at"] = datetime.now().isoformat()
    
    def get_run(self, run_id: str) -> Optional[Dict]:
        """Retrieve a run by ID"""
        return self._runs.get(run_id)
    
    def list_runs(self) -> list[str]:
        """List all run IDs"""
        return list(self._runs.keys())


# Global store instances
graph_store = GraphStore()
run_store = RunStore()
