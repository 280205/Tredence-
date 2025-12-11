"""
Tool registry for managing reusable functions that nodes can call.
"""
from typing import Dict, Callable, Any
from app.workflow_engine import WorkflowState


class ToolRegistry:
    """
    Global registry for managing tools (functions) that can be used by workflow nodes.
    """
    
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        
    def register(self, name: str, function: Callable):
        """Register a new tool"""
        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered")
        self._tools[name] = function
        
    def get(self, name: str) -> Callable:
        """Get a tool by name"""
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' is not registered")
        return self._tools[name]
    
    def list_tools(self) -> list[str]:
        """List all registered tool names"""
        return list(self._tools.keys())
    
    def unregister(self, name: str):
        """Remove a tool from the registry"""
        if name in self._tools:
            del self._tools[name]


# Global tool registry instance
tool_registry = ToolRegistry()


# Example tools for code review workflow
def extract_functions(state: WorkflowState) -> Dict[str, Any]:
    """
    Extract functions from code.
    This is a simplified version that simulates function extraction.
    """
    code = state.get("code", "")
    
    # Simple simulation: count number of "def " occurrences
    function_count = code.count("def ")
    
    # Extract function names (simplified)
    functions = []
    lines = code.split("\n")
    for line in lines:
        if line.strip().startswith("def "):
            func_name = line.split("def ")[1].split("(")[0].strip()
            functions.append(func_name)
    
    state.log(f"Extracted {function_count} functions: {', '.join(functions)}")
    
    return {
        "function_count": function_count,
        "functions": functions,
        "extraction_complete": True
    }


def check_complexity(state: WorkflowState) -> Dict[str, Any]:
    """
    Check code complexity.
    Simple heuristic based on lines of code and nesting.
    """
    code = state.get("code", "")
    lines = code.split("\n")
    
    # Simple complexity score based on:
    # - Number of lines
    # - Indentation levels (nesting)
    # - Number of control structures
    
    line_count = len([l for l in lines if l.strip()])
    max_indent = 0
    control_structures = 0
    
    for line in lines:
        stripped = line.lstrip()
        if stripped:
            indent = len(line) - len(stripped)
            max_indent = max(max_indent, indent // 4)
            
            if any(keyword in stripped for keyword in ["if ", "for ", "while ", "try:", "except"]):
                control_structures += 1
    
    # Calculate complexity score (0-100)
    complexity_score = min(100, (line_count // 2) + (max_indent * 10) + (control_structures * 5))
    
    state.log(f"Complexity analysis: {line_count} lines, max nesting: {max_indent}, complexity score: {complexity_score}")
    
    return {
        "line_count": line_count,
        "max_nesting": max_indent,
        "complexity_score": complexity_score,
        "control_structures": control_structures
    }


def detect_issues(state: WorkflowState) -> Dict[str, Any]:
    """
    Detect basic code issues and smells.
    """
    code = state.get("code", "")
    issues = []
    
    # Check for common issues
    if "TODO" in code or "FIXME" in code:
        issues.append("Contains TODO/FIXME comments")
    
    if code.count("def ") > 10:
        issues.append("Too many functions in one file (>10)")
    
    # Check for long lines
    long_lines = [i for i, line in enumerate(code.split("\n"), 1) if len(line) > 100]
    if long_lines:
        issues.append(f"Long lines detected (>100 chars) at lines: {long_lines[:3]}")
    
    # Check for missing docstrings
    lines = code.split("\n")
    for i, line in enumerate(lines):
        if line.strip().startswith("def "):
            # Check if next non-empty line is a docstring
            next_line_idx = i + 1
            while next_line_idx < len(lines) and not lines[next_line_idx].strip():
                next_line_idx += 1
            
            if next_line_idx >= len(lines) or not lines[next_line_idx].strip().startswith('"""'):
                func_name = line.split("def ")[1].split("(")[0]
                issues.append(f"Missing docstring for function: {func_name}")
                break  # Just report first one
    
    issue_count = len(issues)
    state.log(f"Detected {issue_count} issues: {issues}")
    
    return {
        "issues": issues,
        "issue_count": issue_count
    }


def suggest_improvements(state: WorkflowState) -> Dict[str, Any]:
    """
    Suggest improvements based on detected issues and complexity.
    """
    complexity_score = state.get("complexity_score", 0)
    issue_count = state.get("issue_count", 0)
    issues = state.get("issues", [])
    
    suggestions = []
    
    # Complexity-based suggestions
    if complexity_score > 70:
        suggestions.append("Consider breaking down complex functions into smaller ones")
        suggestions.append("High complexity detected - refactor to improve maintainability")
    
    if state.get("max_nesting", 0) > 3:
        suggestions.append("Deep nesting detected - consider extracting nested logic")
    
    # Issue-based suggestions
    for issue in issues:
        if "TODO" in issue:
            suggestions.append("Complete or remove TODO/FIXME comments")
        elif "docstring" in issue:
            suggestions.append("Add docstrings to all functions for better documentation")
        elif "Long lines" in issue:
            suggestions.append("Break long lines to improve readability")
    
    # Calculate quality score (0-100)
    quality_score = max(0, 100 - complexity_score // 2 - issue_count * 10)
    
    state.log(f"Generated {len(suggestions)} suggestions. Quality score: {quality_score}")
    
    return {
        "suggestions": suggestions,
        "quality_score": quality_score,
        "review_complete": quality_score >= state.get("quality_threshold", 70)
    }


# Register default tools
tool_registry.register("extract_functions", extract_functions)
tool_registry.register("check_complexity", check_complexity)
tool_registry.register("detect_issues", detect_issues)
tool_registry.register("suggest_improvements", suggest_improvements)
