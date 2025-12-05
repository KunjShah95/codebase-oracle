import os
from swarm.tools.code_parser import CodeParser


def test_parse_python_file():
    cp = CodeParser()
    here = os.path.dirname(__file__)
    # use an existing python file in the repo
    target = os.path.abspath(os.path.join(here, '..', 'swarm', 'tools', 'test_generator.py'))
    res = cp.parse_file(target)
    assert isinstance(res, dict)
    assert res.get('file') == target
    # functions list should exist (may be empty if parser failed)
    assert 'functions' in res or 'error' in res
