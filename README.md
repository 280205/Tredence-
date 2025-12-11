# Workflow Engine - A Simplified LangGraph Alternative

> **AI Engineering Internship Assignment**

A minimal, production-ready workflow/graph engine for Python with support for nodes, edges, state management, conditional branching, and looping. Built with FastAPI.

---

## How to Run

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Required: Python 3.8+, FastAPI 0.109.0, Uvicorn 0.27.0, Pydantic 2.5.3

### 2. Start the Server

```bash
python -m uvicorn app.main:app --reload
```

Or use the batch script (Windows): `start_server.bat`

- Server: http://localhost:8000
- Interactive API docs: http://localhost:8000/docs

### 3. Run the Example

```bash
python example_workflow.py
```

Or use: `run_demo.bat`

This runs the Code Review Mini-Agent workflow demonstrating:
- Sequential node execution (4 steps)
- State management across nodes
- Looping until quality threshold met
- All 4 registered tools in action

### 4. Test Installation

```bash
python test_installation.py
```

Runs 5 tests covering imports, workflow engine, tools, storage, and models.

---

## What Your Workflow Engine Supports

### Core Features

**Nodes - Three Types:**
- `standard` - Execute a registered tool function
- `conditional` - Route based on state conditions (via conditional edges)
- `loop` - Repeat execution until condition met (with safety limits)

**State Management:**
- Pydantic-based `WorkflowState` with type safety
- Dictionary data flows through all nodes
- Automatic execution logging
- Loop iteration tracking
- State update and retrieval methods

**Edges:**
- Sequential flow between nodes
- Conditional routing with 6 operators: `==`, `!=`, `>`, `>=`, `<`, `<=`
- Multiple edges from one node (branching)
- Example: `"condition": "complexity_score >= 50"`

**Branching Logic:**
- Conditional edges evaluate state values
- First matching condition determines next node
- Supports complex decision trees

**Looping:**
- Nodes repeat until `loop_condition` is met
- Configurable `max_iterations` (default: 10)
- Iteration count tracked automatically
- Safe termination guaranteed

### Tool Registry

**Pre-registered Tools (4):**
1. `extract_functions` - Parse and extract function definitions from code
2. `check_complexity` - Analyze code complexity (lines, nesting, control structures)
3. `detect_issues` - Find TODOs, long lines, missing docstrings
4. `suggest_improvements` - Generate quality score and recommendations

**Custom Tools:**
- Easy registration: `tool_registry.register("name", function)`
- Tools receive `WorkflowState` and return dict of updates
- Thread-safe registry with introspection

### REST API (7 Endpoints)

**Core (3 required):**
- `POST /graph/create` - Create workflow from nodes/edges definition
- `POST /graph/run` - Execute workflow with initial state
- `GET /graph/state/{run_id}` - Query workflow status and results

**Additional (4 bonus):**
- `GET /graph/list` - List all created graphs
- `GET /tools/list` - List registered tools  
- `GET /health` - Health check
- `GET /` - API info

**Features:**
- FastAPI with automatic OpenAPI docs at `/docs`
- Pydantic validation for all requests/responses
- Comprehensive error handling
- Unique IDs for graphs and runs

### Storage & Monitoring

- In-memory storage (GraphStore, RunStore)
- Run tracking with unique run_id
- Complete execution logs
- Timestamps (created_at, completed_at)
- Easy to replace with database backend

### Example: Code Review Workflow

The included `example_workflow.py` demonstrates a 4-node workflow:

```python
workflow = {
  "nodes": [
    {"name": "extract", "type": "standard", "function": "extract_functions"},
    {"name": "analyze", "type": "standard", "function": "check_complexity"},
    {"name": "detect", "type": "standard", "function": "detect_issues"},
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
```

**Flow:**
1. Extract functions from code
2. Analyze complexity
3. Detect issues
4. Loop: Suggest improvements until quality >= 70 (max 5 iterations)

**State Evolution:**
- Initial: `{code: "...", quality_threshold: 70}`
- After extract: `+ function_count, functions[]`
- After analyze: `+ complexity_score, line_count`
- After detect: `+ issue_count, issues[]`
- After improve: `+ quality_score, suggestions[]`

---

## What You Would Improve with More Time

### 1. Advanced Execution Features

**Parallel Node Execution:**
- Execute independent branches concurrently
- Async/await support throughout
- Thread pool for parallel tool execution
- Merge nodes to combine parallel results

**Streaming & Real-time Updates:**
- WebSocket endpoint for live execution updates
- Server-Sent Events (SSE) for progress streaming
- Callback hooks for node completion
- Progress percentage tracking

**Sub-workflows:**
- Nodes that call other workflows
- Workflow composition and reuse
- Parameter passing between workflows
- Nested state management

### 2. Enhanced Condition System

**Expression Parser:**
- Complex boolean logic: `(x > 5 AND y < 10) OR z == "test"`
- Built-in functions: `len()`, `contains()`, `regex_match()`
- Variable interpolation
- Custom operator support

**Dynamic Routing:**
- Computed edge selection at runtime
- AI-based decision nodes
- External service condition evaluation
- A/B testing support

### 3. Persistence & Scalability

**Database Integration:**
- PostgreSQL/MySQL for graph and run storage
- Redis for state caching
- MongoDB for execution logs
- Migration scripts included

**Workflow Versioning:**
- Track workflow changes over time
- Rollback to previous versions
- A/B test different workflow versions
- Audit trail of modifications

**Distributed Execution:**
- Celery task queue integration
- Kubernetes-based scaling
- Multi-instance coordination
- Load balancing across nodes

### 4. Monitoring & Observability

**Metrics & Analytics:**
- Prometheus metrics export
- Execution time tracking per node
- Success/failure rates
- Resource usage monitoring

**Logging & Debugging:**
- Structured logging (JSON format)
- Log levels per node
- Debug mode with detailed traces
- Integration with ELK stack

**Visualization:**
- Web UI for workflow visualization
- Real-time execution flowcharts
- State inspection tools
- Historical run comparison

### 5. Developer Experience

**Workflow Definition:**
- YAML/JSON schema validation
- Visual workflow builder UI
- Python DSL for defining workflows
- Template library for common patterns

**Testing & Validation:**
- Dry-run mode (validate without executing)
- Mock tools for testing
- Workflow simulation
- Integration test framework
- Code coverage for custom tools

**CLI Tools:**
- Command-line workflow management
- Bulk workflow operations
- Export/import workflows
- Migration utilities

### 6. Security & Reliability

**Authentication & Authorization:**
- API key/token authentication
- Role-based access control (RBAC)
- Workflow execution permissions
- Rate limiting per user

**Input Validation:**
- Sanitization of all inputs
- Maximum state size limits
- Timeout configurations
- Resource quota enforcement

**Error Handling:**
- Retry logic with exponential backoff
- Circuit breaker pattern
- Dead letter queue for failed runs
- Automatic state recovery

### 7. Additional Features

**Scheduling:**
- Cron-based workflow execution
- One-time scheduled runs
- Recurring workflows
- Time-based triggers

**Notifications:**
- Email/Slack on workflow completion
- Webhook calls for events
- Custom notification handlers
- Alert rules for failures

**Data Integration:**
- Input/output adapters for common formats
- Database connectors
- API client tools
- File system operations

**Advanced Node Types:**
- Human-in-the-loop nodes (wait for approval)
- Timer nodes (delay execution)
- Aggregation nodes (combine data)
- Transform nodes (data manipulation)

---

## Project Structure

```
Tredence/
├── app/
│   ├── __init__.py           # Package initialization
│   ├── main.py              # FastAPI app & 7 endpoints (200 lines)
│   ├── workflow_engine.py   # Core engine logic (320 lines)
│   ├── tool_registry.py     # Tool management & 4 tools (210 lines)
│   ├── storage.py           # In-memory storage (85 lines)
│   └── models.py            # Pydantic models (110 lines)
├── example_workflow.py      # Code Review demo (250 lines)
├── advanced_examples.py     # 5 feature demos (350 lines)
├── test_installation.py     # Test suite (180 lines)
├── requirements.txt         # Dependencies
├── README.md               # This file
└── *.bat                   # Windows utility scripts
```

**Total:** ~2,000 lines of production-quality Python code

---

## Design Decisions

**Why In-Memory Storage?**
- Simplicity for demonstration
- Fast execution
- Easy to understand
- Trivial to replace with database (interface already defined)

**Why Synchronous Execution?**
- Deterministic behavior
- Easier to debug
- Clear execution order
- Foundation for async extension

**Why Simple String Conditions?**
- Minimal dependencies
- Easy to understand
- Covers common use cases
- Can be extended to full expression parser

**Why Pydantic?**
- Type safety without runtime overhead
- Automatic validation
- Self-documenting schemas
- FastAPI integration

---

## API Quick Reference

### Create Workflow
```bash
curl -X POST http://localhost:8000/graph/create \
  -H "Content-Type: application/json" \
  -d '{
    "nodes": [{"name": "test", "type": "standard", "function": "extract_functions"}],
    "edges": [],
    "start_node": "test"
  }'
```

### Run Workflow
```bash
curl -X POST http://localhost:8000/graph/run \
  -H "Content-Type: application/json" \
  -d '{
    "graph_id": "YOUR_GRAPH_ID",
    "initial_state": {"code": "def test(): pass"}
  }'
```

### Query State
```bash
curl http://localhost:8000/graph/state/YOUR_RUN_ID
```

---

## Assignment Fulfillment Summary

**Part 1: Workflow Engine**
- Nodes: 3 types (standard, conditional via edges, loop)
- State: Pydantic model with logging
- Edges: Sequential and conditional
- Branching: 6 comparison operators
- Looping: Safe iteration with limits

**Part 2: Tool Registry**
- Dictionary-based storage
- 4 pre-registered code review tools
- Easy custom tool registration

**Part 3: FastAPI Endpoints**
- POST /graph/create
- POST /graph/run  
- GET /graph/state/{run_id}
- Plus 4 bonus endpoints

**Part 4: Sample Workflow**
- Code Review Mini-Agent
- 4 nodes with sequential flow
- Loop node until quality threshold
- Demonstrates all features

**Part 5: Documentation**
- How to run: Installation, server, examples
- What it supports: Complete feature list
- Future improvements: Detailed enhancement plan

---

## Additional Resources

- **Interactive API Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc
- **Example Scripts**: `example_workflow.py`, `advanced_examples.py`
- **Test Suite**: `test_installation.py`

---

Built with Python, FastAPI, and Pydantic. Demonstrates clean architecture, type safety, and production-ready code structure.
