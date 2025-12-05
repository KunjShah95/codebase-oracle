from typing import Dict, Any

class BaseParser:
    """Abstract parser interface for language-specific parsers."""
    def parse_file(self, filepath: str) -> Dict[str, Any]:
        raise NotImplementedError()

    def parse_directory(self, directory: str) -> Dict[str, Any]:
        raise NotImplementedError()

    def get_function_code(self, filepath: str, function_name: str) -> str:
        raise NotImplementedError()
