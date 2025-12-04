from setuptools import setup, find_packages

setup(
    name="codebase-swarm",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "openai>=1.0.0",
        "chromadb>=0.4.0",
        "tree-sitter>=0.20.0",
        "tree-sitter-python>=0.20.0",
        "pydantic>=2.0.0",
        "pyyaml>=6.0",
        "click>=8.0",
        "gitpython>=3.1.0",
        "rich>=13.0.0",
    ],
    entry_points={
        "console_scripts": [
            "swarm=swarm.cli:main",
        ],
    },
)
