from ..parsers.base_parser import BaseParser
from ..parsers import register_parser
from typing import Dict, Any

class GoParser(BaseParser):
    """Minimal Go parser stub using simple text heuristics.

    For production use, integrate `go/parser` via subprocess or a proper Go AST bridge.
    """
    def parse_file(self, filepath: str) -> Dict[str, Any]:
        try:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
        except FileNotFoundError:
            return {"error": f"File not found: {filepath}"}

        functions = []
        classes = []

        for line_no, line in enumerate(content.split('\n'), start=1):
            line_strip = line.strip()
            if line_strip.startswith('func '):
                # func Name(...)
                parts = line_strip.split()
                if len(parts) >= 2:
                    name = parts[1].split('(')[0]
                    functions.append({"name": name, "line": line_no})

        return {"file": filepath, "functions": functions, "classes": classes, "line_count": len(content.split('\n'))}

    def parse_directory(self, directory: str) -> Dict[str, Any]:
        import os
        results = {}
        for root, _, files in os.walk(directory):
            for file in files:
                if file.endswith('.go'):
                    filepath = os.path.join(root, file)
                    results[filepath] = self.parse_file(filepath)
        return results

    def get_function_code(self, filepath: str, function_name: str) -> str:
        try:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
        except FileNotFoundError:
            return ''

        out = []
        capture = False
        for line in lines:
            if not capture and f'func {function_name}' in line:
                capture = True
            if capture:
                out.append(line)
                if line.strip().endswith('}'):  # naive end
                    break

        return ''.join(out)


register_parser('go', GoParser())
