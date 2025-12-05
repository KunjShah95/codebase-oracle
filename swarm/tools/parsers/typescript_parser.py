from ..parsers.base_parser import BaseParser
from ..parsers import register_parser
from typing import Dict, Any

class TypeScriptParser(BaseParser):
    """Lightweight TypeScript parser stub using simple heuristics.

    For robust parsing, integrate a TypeScript AST parser (e.g., tree-sitter or
    the TypeScript compiler API via subprocess).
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
            # export function foo() / function foo()
            if ('function ' in line_strip and '(' in line_strip and ')' in line_strip):
                parts = line_strip.split()
                # capture simple cases: function name(
                for part in parts:
                    if part.startswith('function') and '(' in part:
                        name = part.replace('function', '').split('(')[0].strip()
                        if name:
                            functions.append({"name": name, "line": line_no})
            # const foo = () =>
            if '=' in line_strip and '=>' in line_strip:
                left = line_strip.split('=')[0].strip()
                if left:
                    name = left.split()[-1]
                    functions.append({"name": name, "line": line_no})

            if line_strip.startswith('class '):
                parts = line_strip.split()
                if len(parts) >= 2:
                    name = parts[1].split('{')[0]
                    classes.append({"name": name, "line": line_no})

        return {"file": filepath, "functions": functions, "classes": classes, "line_count": len(content.split('\n'))}

    def parse_directory(self, directory: str) -> Dict[str, Any]:
        import os
        results = {}
        for root, _, files in os.walk(directory):
            for file in files:
                if file.endswith('.ts') or file.endswith('.tsx'):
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
            if not capture and (f'function {function_name}' in line or f'{function_name} = ' in line):
                capture = True
            if capture:
                out.append(line)
                if line.strip().endswith('}'):
                    break

        return ''.join(out)


register_parser('typescript', TypeScriptParser())
register_parser('ts', TypeScriptParser())
