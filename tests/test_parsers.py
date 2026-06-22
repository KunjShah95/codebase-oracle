"""Tests for RepoChat parsers — AST chunking."""

import os
import tempfile

from repo_chat.parsers import chunk_python, chunk_file, should_skip_dir, should_skip_file, CodeChunk


class TestChunkPython:
    def test_extracts_functions(self):
        code = """
def hello():
    pass

def world():
    pass
"""
        chunks = chunk_python("test.py", code)
        names = [c.name for c in chunks]
        assert "hello" in names
        assert "world" in names

    def test_extracts_classes_with_methods(self):
        code = """
class MyClass:
    def __init__(self):
        pass

    def do_something(self):
        pass
"""
        chunks = chunk_python("test.py", code)
        names = [c.name for c in chunks]
        assert "MyClass.__init__" in names
        assert "MyClass.do_something" in names
        assert "MyClass" in names

    def test_extracts_docstrings(self):
        code = '''
def hello():
    """Say hello."""
    pass
'''
        chunks = chunk_python("test.py", code)
        fn = [c for c in chunks if c.name == "hello"][0]
        assert fn.docstring == "Say hello."

    def test_syntax_error_fallback(self):
        code = "def broken(:\n  pass"
        chunks = chunk_python("test.py", code)
        assert len(chunks) >= 1
        assert chunks[0].chunk_type == "file"

    def test_empty_file(self):
        chunks = chunk_python("test.py", "")
        assert chunks == []

    def test_preserves_line_numbers(self):
        code = "\n\ndef hello():\n    pass\n"
        chunks = chunk_python("test.py", code)
        assert chunks[0].start_line == 3

    def test_async_functions(self):
        code = """
async def fetch():
    pass
"""
        chunks = chunk_python("test.py", code)
        assert any(c.name == "fetch" for c in chunks)


class TestChunkFile:
    def test_python_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write("def foo():\n    pass\n")
            f.flush()
            f.close()
            chunks = chunk_file(f.name)
            os.unlink(f.name)
        assert len(chunks) >= 1
        assert chunks[0].language == "python"

    def test_skip_binary(self):
        assert should_skip_file("image.png")
        assert should_skip_file("lib.so")
        assert not should_skip_file("main.py")

    def test_skip_dirs(self):
        assert should_skip_dir(".git")
        assert should_skip_dir("node_modules")
        assert not should_skip_dir("src")

    def test_non_python_fallback(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".js", delete=False) as f:
            f.write("// hello\nfunction foo() {}\n" * 30)
            f.flush()
            f.close()
            chunks = chunk_file(f.name)
            os.unlink(f.name)
        assert len(chunks) >= 1

    def test_empty_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write("")
            f.flush()
            f.close()
            chunks = chunk_file(f.name)
            os.unlink(f.name)
        assert chunks == []
