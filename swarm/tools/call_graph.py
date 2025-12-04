import ast
from typing import Dict, List, Set
import os
class CallGraphBuilder:
    def __init__(self):
        self.call_graph = {}
        self.defined_functions = set()
    
    def build(self, directory: str) -> Dict[str, List[str]]:
        self.call_graph = {}
        self.defined_functions = set()
        
        # First pass: find all function definitions
        for root, _, files in os.walk(directory):
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    self._find_functions(filepath)
        
        # Second pass: build call graph
        for root, _, files in os.walk(directory):
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    self._build_graph(filepath)
        
        return self.call_graph
    
    def _find_functions(self, filepath: str):
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            try:
                tree = ast.parse(f.read())
            except:
                return
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                self.defined_functions.add(node.name)
            elif isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        self.defined_functions.add(f"{node.name}.{item.name}")
    
    def _build_graph(self, filepath: str):
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            try:
                tree = ast.parse(f.read())
            except:
                return
        
        current_function = None
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                current_function = node.name
                if current_function not in self.call_graph:
                    self.call_graph[current_function] = []
            
            elif isinstance(node, ast.Call):
                if current_function:
                    func_name = self._get_func_name(node)
                    if func_name and func_name in self.defined_functions:
                        self.call_graph[current_function].append(func_name)
    
    def _get_func_name(self, node: ast.Call) -> str:
        if isinstance(node.func, ast.Name):
            return node.func.id
        elif isinstance(node.func, ast.Attribute):
            return node.func.attr
        return ""
    
    def get_dependencies(self, function_name: str) -> List[str]:
        return self.call_graph.get(function_name, [])
    
    def get_dependents(self, function_name: str) -> List[str]:
        dependents = []
        for func, deps in self.call_graph.items():
            if function_name in deps:
                dependents.append(func)
        return dependents
    
    def find_paths(self, start: str, end: str) -> List[List[str]]:
        paths = []
        visited = set()
        
        def dfs(current: str, path: List[str]):
            if current == end:
                paths.append(path.copy())
                return
            
            visited.add(current)
            
            for dep in self.call_graph.get(current, []):
                if dep not in visited:
                    dfs(dep, path + [dep])
            
            visited.remove(current)
        
        dfs(start, [start])
        return paths
