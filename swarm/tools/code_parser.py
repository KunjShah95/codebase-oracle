import os
from typing import Dict, Any
from .parsers import get_parser


EXTENSION_TO_LANGUAGE = {
    '.py': 'python',
    '.pyw': 'python',
    '.js': 'javascript',
    '.mjs': 'javascript',
    '.cjs': 'javascript',
    '.jsx': 'javascript',
    '.ts': 'typescript',
    '.tsx': 'typescript',
    '.go': 'go',
    '.java': 'java',
    '.kt': 'kotlin',
    '.cs': 'csharp',
    '.php': 'php',
    '.rb': 'ruby',
    '.rs': 'rust',
    '.cpp': 'cpp',
    '.cc': 'cpp',
    '.c': 'c',
    '.h': 'c',
    '.swift': 'swift',
    '.scala': 'scala',
    '.pl': 'perl',
    '.pm': 'perl'
}


class CodeParser:
    """Delegates parsing to language-specific parser implementations registered in
    `swarm.tools.parsers`.
    """
    def __init__(self):
        self.parsed_files = {}

    def _select_parser_for(self, filepath: str):
        _, ext = os.path.splitext(filepath)
        lang = EXTENSION_TO_LANGUAGE.get(ext.lower())
        # Prefer tree-sitter if available and it supports languages (scaffolded)
        tree_parser = get_parser('tree_sitter')
        if tree_parser is not None and hasattr(tree_parser, 'supports_language'):
            # If tree-sitter was loaded, prefer it
            try:
                if tree_parser.supports_language(lang):
                    return tree_parser
            except Exception:
                # fall through to other parsers
                pass

        parser = None
        if lang:
            parser = get_parser(lang)

        if parser is None:
            # fallback to generic parser if no language-specific parser is registered
            parser = get_parser('generic') or get_parser('python')

        return parser

    def parse_file(self, filepath: str) -> Dict[str, Any]:
        parser = self._select_parser_for(filepath)
        if parser is None:
            return {"error": "No parser available"}
        return parser.parse_file(filepath)

    def parse_directory(self, directory: str) -> Dict[str, Any]:
        results = {}
        for root, _, files in os.walk(directory):
            for file in files:
                filepath = os.path.join(root, file)
                parser = self._select_parser_for(filepath)
                if parser:
                    results[filepath] = parser.parse_file(filepath)
        return results

    def get_function_code(self, filepath: str, function_name: str) -> str:
        parser = self._select_parser_for(filepath)
        if parser is None:
            return ''
        return parser.get_function_code(filepath, function_name)
