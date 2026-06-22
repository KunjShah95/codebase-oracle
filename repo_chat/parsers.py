"""AST-based code chunking for RepoChat.

Extracts functions, classes, and methods from source code files.
Falls back to line-based chunking for unsupported languages.
"""

from __future__ import annotations

import ast
import os
import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CodeChunk:
    content: str
    file_path: str
    start_line: int
    end_line: int
    name: Optional[str] = None
    chunk_type: str = "file"  # "function", "class", "method", "file"
    language: str = ""
    docstring: Optional[str] = None

    @property
    def display_name(self) -> str:
        if self.name:
            return f"{self.name} ({self.file_path}:{self.start_line})"
        return f"{self.file_path}:{self.start_line}-{self.end_line}"


# Extensions we can parse with AST
AST_LANGUAGES = {
    ".py": "python",
}

# All supported extensions
SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java",
    ".rb", ".php", ".c", ".cpp", ".h", ".cs", ".swift", ".kt",
    ".sh", ".bash", ".yaml", ".yml", ".toml", ".json", ".md",
    ".txt", ".html", ".css", ".scss", ".sql", ".env", ".dockerfile",
}

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "env",
    ".tox", ".mypy_cache", ".pytest_cache", "dist", "build",
    ".next", ".nuxt", "target", "vendor",
}

SKIP_EXTENSIONS = {
    ".pyc", ".pyo", ".so", ".dylib", ".dll", ".exe", ".bin",
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".woff", ".woff2",
    ".ttf", ".eot", ".mp3", ".mp4", ".zip", ".tar", ".gz",
}


def chunk_python(file_path: str, content: str) -> list[CodeChunk]:
    """Parse Python file with AST and extract functions/classes."""
    chunks = []
    try:
        tree = ast.parse(content)
    except SyntaxError:
        return _fallback_chunk(file_path, content, "python")

    lines = content.split("\n")

    for node in ast.iter_child_nodes(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = node.lineno - 1
            end = _find_end(node, lines)
            docstring = ast.get_docstring(node)
            chunks.append(CodeChunk(
                content="\n".join(lines[start:end]),
                file_path=file_path,
                start_line=start + 1,
                end_line=end,
                name=node.name,
                chunk_type="function",
                language="python",
                docstring=docstring,
            ))
        elif isinstance(node, ast.ClassDef):
            start = node.lineno - 1
            end = _find_end(node, lines)
            docstring = ast.get_docstring(node)

            # Extract methods
            for item in ast.iter_child_nodes(node):
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    m_start = item.lineno - 1
                    m_end = _find_end(item, lines)
                    m_docstring = ast.get_docstring(item)
                    chunks.append(CodeChunk(
                        content="\n".join(lines[m_start:m_end]),
                        file_path=file_path,
                        start_line=m_start + 1,
                        end_line=m_end,
                        name=f"{node.name}.{item.name}",
                        chunk_type="method",
                        language="python",
                        docstring=m_docstring,
                    ))

            # Also store the full class
            chunks.append(CodeChunk(
                content="\n".join(lines[start:end]),
                file_path=file_path,
                start_line=start + 1,
                end_line=end,
                name=node.name,
                chunk_type="class",
                language="python",
                docstring=docstring,
            ))

    if not chunks:
        return _fallback_chunk(file_path, content, "python")

    return chunks


def _find_end(node: ast.AST, lines: list[str]) -> int:
    """Find the last line of an AST node."""
    end = node.lineno
    for child in ast.walk(node):
        if hasattr(child, "end_lineno") and child.end_lineno:
            end = max(end, child.end_lineno)
    # Include trailing blank lines
    while end < len(lines) and not lines[end].strip():
        end += 1
    return end


def _fallback_chunk(file_path: str, content: str, language: str,
                    chunk_size: int = 50, overlap: int = 5) -> list[CodeChunk]:
    """Line-based fallback chunking."""
    lines = content.split("\n")
    chunks = []
    for i in range(0, len(lines), chunk_size - overlap):
        end = min(i + chunk_size, len(lines))
        chunk_lines = lines[i:end]
        if any(l.strip() for l in chunk_lines):
            chunks.append(CodeChunk(
                content="\n".join(chunk_lines),
                file_path=file_path,
                start_line=i + 1,
                end_line=end,
                language=language,
                chunk_type="file",
            ))
    return chunks


def chunk_file(file_path: str) -> list[CodeChunk]:
    """Chunk a file using the appropriate parser."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext in SKIP_EXTENSIONS:
        return []

    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
    except (OSError, PermissionError):
        return []

    if not content.strip():
        return []

    if ext == ".py":
        return chunk_python(file_path, content)

    # For other languages, use fallback chunking
    lang = ext.lstrip(".")
    return _fallback_chunk(file_path, content, lang)


def should_skip_dir(dirname: str) -> bool:
    return dirname in SKIP_DIRS or dirname.startswith(".")


def should_skip_file(filename: str) -> bool:
    ext = os.path.splitext(filename)[1].lower()
    return ext in SKIP_EXTENSIONS
