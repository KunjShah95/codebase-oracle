from typing import Dict

parser_registry: Dict[str, object] = {}

def register_parser(name: str, parser_obj: object):
    parser_registry[name] = parser_obj

def get_parser(name: str):
    return parser_registry.get(name)


# Import built-in parser modules so they register themselves on package import.
try:
    from . import python_parser  # noqa: F401
except Exception:
    pass
try:
    from . import js_parser  # noqa: F401
except Exception:
    pass
try:
    from . import go_parser  # noqa: F401
except Exception:
    pass
try:
    from . import typescript_parser  # noqa: F401
except Exception:
    pass
try:
    from . import generic_parser  # noqa: F401
except Exception:
    pass
try:
    from . import tree_sitter_parser  # noqa: F401
except Exception:
    pass
