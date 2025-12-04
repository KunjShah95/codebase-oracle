from swarm.agents.base_agent import BaseAgent
from swarm.models import Task
from typing import Dict, Any, List
import ast
import os

class ArchitectAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Architect",
            role="Analyzes architecture and dependencies",
            tools=["code_parser", "call_graph_builder", "import_analyzer"],
            expertise=["design_patterns", "clean_architecture", "scalability"]
        )
    
    def execute(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        target = task.target
        
        # Parse the codebase
        parser = self.get_tool("code_parser")
        call_graph = self.get_tool("call_graph_builder")
        
        # Analyze architecture
        structure = parser.parse_directory(target)
        dependencies = call_graph.build(target)
        
        # Identify critical paths
        critical_paths = self._identify_critical_paths(dependencies)
        
        # Generate architecture diagram
        diagram = self._generate_mermaid_diagram(structure, dependencies)
        
        return {
            "structure": structure,
            "dependencies": dependencies,
            "critical_paths": critical_paths,
            "diagram": diagram,
            "recommendations": self._generate_recommendations(structure, dependencies)
        }
    
    def _identify_critical_paths(self, dependencies: Dict[str, Any]) -> List[List[str]]:
        # Simple implementation: find longest paths
        paths = []
        visited = set()
        
        def dfs(node: str, path: List[str]):
            if node in visited:
                return
            visited.add(node)
            path.append(node)
            
            if node not in dependencies or not dependencies[node]:
                paths.append(path.copy())
            else:
                for dep in dependencies[node]:
                    dfs(dep, path)
            
            path.pop()
            visited.remove(node)
        
        # Start from entry points
        entry_points = [k for k, v in dependencies.items() if not v]
        for entry in entry_points:
            dfs(entry, [])
        
        return sorted(paths, key=len, reverse=True)[:5]
    
    def _generate_mermaid_diagram(self, structure: Dict[str, Any], dependencies: Dict[str, Any]) -> str:
        diagram = "graph TD\n"
        
        for file, funcs in structure.items():
            file_node = file.replace(".", "_").replace("/", "_")
            diagram += f"    {file_node}[{file}]\\n"
            
            for func in funcs:
                func_node = f"{file_node}_{func}"
                diagram += f"    {file_node} --> {func_node}[{func}]\\n"
                
                if func in dependencies:
                    for dep in dependencies[func]:
                        dep_node = f"{file_node}_{dep}"
                        diagram += f"    {func_node} --> {dep_node}\\n"
        
        return diagram
    
    def _generate_recommendations(self, structure: Dict[str, Any], dependencies: Dict[str, Any]) -> List[str]:
        recommendations = []
        
        # Check for circular dependencies
        cycles = self._detect_cycles(dependencies)
        if cycles:
            recommendations.append(f"Found {len(cycles)} circular dependencies. Consider refactoring.")
        
        # Check for god classes
        for file, funcs in structure.items():
            if len(funcs) > 20:
                recommendations.append(f"{file} has {len(funcs)} functions. Consider splitting.")
        
        # Check for orphaned functions
        all_deps = set()
        for deps in dependencies.values():
            all_deps.update(deps)
        
        orphaned = [f for f in dependencies.keys() if f not in all_deps]
        if orphaned:
            recommendations.append(f"Found {len(orphaned)} potentially unused functions.")
        
        return recommendations
    
    def _detect_cycles(self, dependencies: Dict[str, Any]) -> List[List[str]]:
        # Simple cycle detection
        cycles = []
        visited = set()
        stack = []
        
        def dfs(node: str):
            if node in stack:
                cycle_start = stack.index(node)
                cycles.append(stack[cycle_start:] + [node])
                return
            
            if node in visited:
                return
            
            visited.add(node)
            stack.append(node)
            
            for dep in dependencies.get(node, []):
                dfs(dep)
            
            stack.pop()
        
        for node in dependencies:
            dfs(node)
        
        return cycles
