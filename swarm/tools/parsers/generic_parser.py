import os
import re
from typing import Dict, Any
from ..parsers.base_parser import BaseParser
from ..parsers import register_parser


class GenericParser(BaseParser):
    """A broad heuristic parser that scans source files for function/class
    like constructs across many languages. This is a fallback when no
    language-specific parser is available.
    """
    FUNC_PATTERNS = [
        r'\bdef\s+(\w+)\s*\(',          # Python
        r'\bfunction\s+(\w+)\s*\(',     # JS/TS
        r'\bfunc\s+(\w+)\s*\(',         # Go
        r'\b(class)\s+(\w+)',             # class declarations
        r'\b(public|private|protected)\s+\w+\s+(\w+)\s*\(', # Java/C#
        r'\bconst\s+(\w+)\s*=\s*\(',   # arrow functions
    ]

    def parse_file(self, filepath: str) -> Dict[str, Any]:
        try:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
        except FileNotFoundError:
            return {"error": f"File not found: {filepath}"}

        functions = []
        classes = []

        for i, line in enumerate(content.split('\n'), start=1):
            stripped = line.strip()
            for pat in self.FUNC_PATTERNS:
                m = re.search(pat, stripped)
                if m:
                    # Heuristic: if pattern captures a name in group 1 or 2
                    name = None
                    if m.lastindex:
                        name = m.group(m.lastindex)
                    if name and 'class' in pat:
                        classes.append({"name": name, "line": i})
                    elif name:
                        functions.append({"name": name, "line": i})
                    break

        return {"file": filepath, "functions": functions, "classes": classes, "line_count": len(content.split('\n'))}

    def parse_directory(self, directory: str) -> Dict[str, Any]:
        results = {}
        for root, _, files in os.walk(directory):
            for file in files:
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
            if not capture and (f'function {function_name}' in line or f'def {function_name}' in line or f'func {function_name}' in line):
                capture = True
            if capture:
                out.append(line)
                if line.strip().endswith('}') or line.strip() == '':
                    break

        return ''.join(out)


register_parser('generic', GenericParser())
