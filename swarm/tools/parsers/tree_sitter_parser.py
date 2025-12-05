"""Tree-sitter integration scaffold.

This module registers a `tree_sitter` based parser when the `tree_sitter`
Python binding is available. It tries to load compiled language grammars from
from typing import Dict, Any
import os

from ..parsers import register_parser

try:
    from tree_sitter import Language, Parser
except Exception:  # pragma: no cover - tree_sitter optional
    Language = None  # type: ignore
    Parser = None  # type: ignore


EXT_TO_LANG = {
    '.py': 'python',
    '.js': 'javascript',
    '.jsx': 'javascript',
    '.ts': 'typescript',
    '.tsx': 'typescript',
    '.go': 'go',
    '.java': 'java',
    '.rs': 'rust',
    '.cpp': 'cpp',
    '.c': 'c',
}


class TreeSitterParser:
    """Tree-sitter based parser wrapper.

    It looks for compiled language shared objects in `TREE_SITTER_LANG_DIR`
    or `vendor/` and attempts to load per-language `Language` objects. If
    unavailable, the parser remains disabled and parse calls return a
    graceful error dictionary.
    """

    def __init__(self):
        self._loaded = False
        self._languages = {}
        self._parser = None
        if Language is not None:
            self._load_language_binaries()

    def _find_candidate_files(self):
        lang_dir = os.environ.get('TREE_SITTER_LANG_DIR')
        candidates = []
        if lang_dir and os.path.isdir(lang_dir):
            # prefer explicit files named like <lang>.so or tree-sitter-<lang>.so
            for fname in os.listdir(lang_dir):
                if fname.endswith('.so') or fname.endswith('.dylib') or fname.endswith('.dll'):
                    candidates.append(os.path.join(lang_dir, fname))

        # vendor path inside this repo
        vendor_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'vendor'))
        if os.path.isdir(vendor_dir):
            for fname in os.listdir(vendor_dir):
                if fname.endswith('.so') or fname.endswith('.dylib') or fname.endswith('.dll'):
                    candidates.append(os.path.join(vendor_dir, fname))

        return candidates

    def _load_language_binaries(self):
        candidates = self._find_candidate_files()
        if not candidates:
            return

        # Try loading any candidate; some bundles provide multiple languages.
        for path in candidates:
            try:
                # Attempt to instantiate a Language for a few likely names; if
                # the bundle supports multiple languages this will succeed for
                # the matching name. We don't assume a single combined name.
                for lang_name in set(EXT_TO_LANG.values()):
                    try:
                        lang_obj = Language(path, lang_name)
                        self._languages[lang_name] = lang_obj
                    except Exception:
                        # not all names will be present in the bundle
                        continue
            except Exception:
                continue

        if self._languages:
            try:
                self._parser = Parser()
                self._loaded = True
            except Exception:
                self._parser = None
                self._loaded = False

    def supports_language(self, lang: str) -> bool:
        if not self._loaded:
            return False
        return lang in self._languages

    def _extract_identifiers(self, source_bytes: bytes, tree) -> Dict[str, Any]:
        # Walk the tree and collect simple function/class-like nodes.
        funcs = []
        classes = []

        def walk(node):
            # Node types vary by grammar; handle common names
            t = node.type
            if t in ('function_definition', 'function_declaration', 'method_definition', 'function_item'):
                # try to find identifier child
                for child in node.children:
                    if child.type in ('identifier', 'name'):
                        name = source_bytes[child.start_byte:child.end_byte].decode('utf-8', errors='replace')
                        funcs.append({'name': name, 'line': child.start_point[0] + 1})
                        break
            elif t in ('class_definition', 'class_declaration', 'struct_item'):
                for child in node.children:
                    if child.type in ('identifier', 'type_identifier', 'name'):
                        name = source_bytes[child.start_byte:child.end_byte].decode('utf-8', errors='replace')
                        classes.append({'name': name, 'line': child.start_point[0] + 1})
                        break

            for c in node.children:
                walk(c)

        walk(tree.root_node)
        return {'functions': funcs, 'classes': classes}

    def parse_file(self, filepath: str) -> Dict[str, Any]:
        if not self._loaded:
            return {"error": "tree-sitter not available or languages not loaded"}

        _, ext = os.path.splitext(filepath)
        lang = EXT_TO_LANG.get(ext.lower())
        lang_obj = self._languages.get(lang)
        if not lang_obj:
            return {"error": f"tree-sitter grammar for {lang or 'unknown'} not loaded"}

        try:
            with open(filepath, 'rb') as f:
                src = f.read()
        except FileNotFoundError:
            return {"error": f"File not found: {filepath}"}

        if self._parser is None:
            return {"error": "parser initialization failed"}

        try:
            self._parser.set_language(lang_obj)
            tree = self._parser.parse(src)
            extracted = self._extract_identifiers(src, tree)
            return {
                'file': filepath,
                'parser': 'tree_sitter',
                'functions': extracted.get('functions', []),
                'classes': extracted.get('classes', []),
                'line_count': len(src.split(b'\n'))
            }
        except Exception as e:
            return {"error": f"tree-sitter parse error: {e}"}

    def parse_directory(self, directory: str) -> Dict[str, Any]:
        results = {}
        for root, _, files in os.walk(directory):
            for file in files:
                filepath = os.path.join(root, file)
                results[filepath] = self.parse_file(filepath)
        return results

    def get_function_code(self, filepath: str, function_name: str) -> str:
        # Not implemented for tree-sitter scaffold; callers should use language-specific parsers
        return ''


# Register parser if tree-sitter is installed (languages may still be missing)
if Language is not None:
    try:
        register_parser('tree_sitter', TreeSitterParser())
    except Exception:
        # registration failure should not break import
        pass
