"""
Core workflow engine for the agent workflow system.
Supports nodes, edges, state management, branching, and looping.
"""
from typing import Dict, Any, Callable, Optional, List
from enum import Enum
from pydantic import BaseModel, Field
import uuid
from datetime import datetime


class NodeType(str, Enum):
    """Type of node in the workflow"""
    STANDARD = "standard"
    CONDITIONAL = "conditional"
    LOOP = "loop"


class Node(BaseModel):
    """Represents a node in the workflow graph"""
    name: str
    type: NodeType = NodeType.STANDARD
    function: Optional[str] = None  # Function name from tool registry
    condition: Optional[str] = None  # For conditional nodes
    loop_condition: Optional[str] = None  # For loop nodes
    max_iterations: int = 10  # Safety limit for loops


class Edge(BaseModel):
    """Represents an edge between nodes"""
    from_node: str
    to_node: str
    condition: Optional[str] = None  # Optional condition for branching


class WorkflowState(BaseModel):
    """Represents the shared state that flows through the workflow"""
    data: Dict[str, Any] = Field(default_factory=dict)
    execution_log: List[str] = Field(default_factory=list)
    iteration_counts: Dict[str, int] = Field(default_factory=dict)
    
    def update(self, key: str, value: Any):
        """Update a value in the state"""
        self.data[key] = value
        
    def get(self, key: str, default: Any = None) -> Any:
        """Get a value from the state"""
        return self.data.get(key, default)
    
    def log(self, message: str):
        """Add a log entry"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.execution_log.append(f"[{timestamp}] {message}")


class WorkflowGraph:
    """
    Core workflow engine that manages nodes, edges, and execution.
    """
    
    def __init__(self, graph_id: Optional[str] = None):
        self.graph_id = graph_id or str(uuid.uuid4())
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.start_node: Optional[str] = None
        self.tool_registry: Dict[str, Callable] = {}
        
    def add_node(self, node: Node):
        """Add a node to the graph"""
        self.nodes[node.name] = node
        if not self.start_node:
            self.start_node = node.name
            
    def add_edge(self, edge: Edge):
        """Add an edge to the graph"""
        if edge.from_node not in self.nodes:
            raise ValueError(f"Source node '{edge.from_node}' does not exist")
        if edge.to_node not in self.nodes:
            raise ValueError(f"Target node '{edge.to_node}' does not exist")
        self.edges.append(edge)
        
    def set_start_node(self, node_name: str):
        """Set the starting node for execution"""
        if node_name not in self.nodes:
            raise ValueError(f"Node '{node_name}' does not exist")
        self.start_node = node_name
        
    def register_tool(self, name: str, function: Callable):
        """Register a tool function that nodes can call"""
        self.tool_registry[name] = function
        
    def _evaluate_condition(self, condition: str, state: WorkflowState) -> bool:
        """
        Evaluate a condition string against the current state.
        Format: "key operator value" (e.g., "quality_score >= 80")
        """
        try:
            # Simple condition parser
            parts = condition.split()
            if len(parts) < 3:
                return False
                
            key = parts[0]
            operator = parts[1]
            value = " ".join(parts[2:])
            
            # Get the actual value from state
            actual_value = state.get(key)
            if actual_value is None:
                return False
            
            # Try to convert value to the same type as actual_value
            try:
                if isinstance(actual_value, bool):
                    compare_value = value.lower() == "true"
                elif isinstance(actual_value, int):
                    compare_value = int(value)
                elif isinstance(actual_value, float):
                    compare_value = float(value)
                else:
                    compare_value = value
            except (ValueError, AttributeError):
                compare_value = value
            
            # Evaluate the condition
            if operator == "==":
                return actual_value == compare_value
            elif operator == "!=":
                return actual_value != compare_value
            elif operator == ">":
                return actual_value > compare_value
            elif operator == ">=":
                return actual_value >= compare_value
            elif operator == "<":
                return actual_value < compare_value
            elif operator == "<=":
                return actual_value <= compare_value
            else:
                return False
        except Exception as e:
            state.log(f"Error evaluating condition '{condition}': {str(e)}")
            return False
    
    def _get_next_node(self, current_node: str, state: WorkflowState) -> Optional[str]:
        """
        Determine the next node based on edges and conditions.
        Supports branching via conditional edges.
        """
        # Find all edges from the current node
        outgoing_edges = [e for e in self.edges if e.from_node == current_node]
        
        if not outgoing_edges:
            return None
        
        # Check conditional edges first
        for edge in outgoing_edges:
            if edge.condition:
                if self._evaluate_condition(edge.condition, state):
                    return edge.to_node
        
        # If no conditional edge matched, use the first unconditional edge
        for edge in outgoing_edges:
            if not edge.condition:
                return edge.to_node
        
        # If all edges had conditions and none matched, return None
        return None
    
    def _execute_node(self, node_name: str, state: WorkflowState) -> WorkflowState:
        """Execute a single node and return the updated state"""
        node = self.nodes[node_name]
        state.log(f"Executing node: {node_name}")
        
        # Get the function to execute
        if node.function and node.function in self.tool_registry:
            func = self.tool_registry[node.function]
            try:
                # Execute the function with the current state
                result = func(state)
                
                # Update state if the function returns something
                if result and isinstance(result, dict):
                    for key, value in result.items():
                        state.update(key, value)
                        
                state.log(f"Node {node_name} completed successfully")
            except Exception as e:
                state.log(f"Error in node {node_name}: {str(e)}")
                raise
        else:
            state.log(f"Warning: No function found for node {node_name}")
        
        return state
    
    def run(self, initial_state: Optional[Dict[str, Any]] = None) -> WorkflowState:
        """
        Execute the workflow from the start node.
        Supports looping and branching.
        """
        if not self.start_node:
            raise ValueError("No start node set for the workflow")
        
        # Initialize state
        state = WorkflowState(data=initial_state or {})
        state.log(f"Starting workflow execution from node: {self.start_node}")
        
        current_node = self.start_node
        visited_nodes = []
        
        while current_node:
            visited_nodes.append(current_node)
            node = self.nodes[current_node]
            
            # Handle loop nodes
            if node.type == NodeType.LOOP:
                # Initialize iteration count for this loop
                if current_node not in state.iteration_counts:
                    state.iteration_counts[current_node] = 0
                
                # Check loop condition
                if node.loop_condition:
                    should_continue = not self._evaluate_condition(
                        node.loop_condition, state
                    )
                    
                    if should_continue and state.iteration_counts[current_node] < node.max_iterations:
                        state.iteration_counts[current_node] += 1
                        state.log(f"Loop iteration {state.iteration_counts[current_node]} for {current_node}")
                        
                        # Execute the node
                        state = self._execute_node(current_node, state)
                        
                        # Continue loop (stay at current node)
                        continue
                    else:
                        if state.iteration_counts[current_node] >= node.max_iterations:
                            state.log(f"Loop {current_node} reached max iterations")
                        else:
                            state.log(f"Loop {current_node} condition met, exiting loop")
            else:
                # Execute regular or conditional node
                state = self._execute_node(current_node, state)
            
            # Get next node
            next_node = self._get_next_node(current_node, state)
            
            if next_node:
                state.log(f"Transitioning from {current_node} to {next_node}")
            else:
                state.log(f"Workflow completed at node: {current_node}")
            
            current_node = next_node
        
        state.log("Workflow execution finished")
        return state
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the graph to a dictionary representation"""
        return {
            "graph_id": self.graph_id,
            "nodes": {name: node.model_dump() for name, node in self.nodes.items()},
            "edges": [edge.model_dump() for edge in self.edges],
            "start_node": self.start_node
        }
