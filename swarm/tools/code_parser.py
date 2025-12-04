import os
import ast
from typing import Dict, List, Any

class CodeParser:
    def __init__(self):
        self.parsed_files = {}
    
    def parse_file(self, filepath: str) -> Dict[str, Any]:
        if not os.path.exists(filepath):
            return {"error": f"File not found: {filepath}"}
        
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            return {"error": f"Syntax error in {filepath}: {e}"}
        
        # Extract functions and classes
        functions = []
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                functions.append({
                    "name": node.name,
                    "line": node.lineno,
                    "args": [arg.arg for arg in node.args.args],
                    "docstring": ast.get_docstring(node)
                })
            elif isinstance(node, ast.ClassDef):
                methods = []
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        methods.append(item.name)
                
                classes.append({
                    "name": node.name,
                    "line": node.lineno,
                    "methods": methods,
                    "docstring": ast.get_docstring(node)
                })
        
        result = {
            "file": filepath,
            "functions": functions,
            "classes": classes,
            "imports": self._extract_imports(tree),
            "line_count": len(content.split('\n'))
        }
        
        self.parsed_files[filepath] = result
        return result
    
    def parse_directory(self, directory: str) -> Dict[str, Any]:
        results = {}
        
        for root, _, files in os.walk(directory):
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    results[filepath] = self.parse_file(filepath)
        
        return results
    
    def _extract_imports(self, tree: ast.AST) -> List[Dict[str, Any]]:
        imports = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        "type": "import",
                        "module": alias.name,
                        "asname": alias.asname
                    })
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imports.append({
                        "type": "from",
                        "module": node.module,
                        "name": alias.name,
                        "asname": alias.asname
                    })
        
        return imports
    
    def get_function_code(self, filepath: str, function_name: str) -> str:
        if filepath not in self.parsed_files:
            self.parse_file(filepath)
        
        result = self.parsed_files.get(filepath, {})
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
        
        # Find the function
        for func in result.get("functions", []):
            if func["name"] == function_name:
                start_line = func["line"] - 1
                # Find end of function (next function or class at same indent)
                end_line = len(lines)
                
                for i in range(start_line + 1, len(lines)):
                    if lines[i].strip() and not lines[i][0].isspace():
                        end_line = i
                        break
                
                return ''.join(lines[start_line:end_line])
        
        return ""
