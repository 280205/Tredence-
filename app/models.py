"""
Pydantic models for API request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List


class NodeDefinition(BaseModel):
    """Definition of a node in the graph"""
    name: str
    type: str = "standard"  # standard, conditional, loop
    function: Optional[str] = None
    condition: Optional[str] = None
    loop_condition: Optional[str] = None
    max_iterations: int = 10


class EdgeDefinition(BaseModel):
    """Definition of an edge in the graph"""
    from_node: str
    to_node: str
    condition: Optional[str] = None


class CreateGraphRequest(BaseModel):
    """Request to create a new workflow graph"""
    nodes: List[NodeDefinition]
    edges: List[EdgeDefinition]
    start_node: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "nodes": [
                    {"name": "extract", "type": "standard", "function": "extract_functions"},
                    {"name": "analyze", "type": "standard", "function": "check_complexity"},
                    {"name": "detect", "type": "standard", "function": "detect_issues"},
                    {"name": "improve", "type": "loop", "function": "suggest_improvements", 
                     "loop_condition": "quality_score >= 70", "max_iterations": 5}
                ],
                "edges": [
                    {"from_node": "extract", "to_node": "analyze"},
                    {"from_node": "analyze", "to_node": "detect"},
                    {"from_node": "detect", "to_node": "improve"}
                ],
                "start_node": "extract"
            }
        }


class CreateGraphResponse(BaseModel):
    """Response after creating a graph"""
    graph_id: str
    message: str


class RunGraphRequest(BaseModel):
    """Request to run a workflow graph"""
    graph_id: str
    initial_state: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "graph_id": "123e4567-e89b-12d3-a456-426614174000",
                "initial_state": {
                    "code": "def hello():\\n    print('Hello')",
                    "quality_threshold": 70
                }
            }
        }


class RunGraphResponse(BaseModel):
    """Response after running a graph"""
    run_id: str
    final_state: Dict[str, Any]
    execution_log: List[str]
    status: str


class GetStateResponse(BaseModel):
    """Response when querying state"""
    run_id: str
    graph_id: str
    status: str
    current_state: Optional[Dict[str, Any]]
    created_at: str
    completed_at: Optional[str]
