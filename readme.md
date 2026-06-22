# Codebase Swarm

![Codebase Swarm Banner](https://img.shields.io/badge/Codebase-Swarm-orange?style=for-the-badge&logo=python)

## Production-Grade Multi-Agent AI Code Analysis

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-blue?logo=langchain)](https://langchain-ai.github.io/langgraph/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![CI](https://github.com/KunjShah01/codebase-swarm/actions/workflows/ci.yml/badge.svg)](https://github.com/KunjShah01/codebase-swarm/actions)

[Quick Start](#quick-start) | [Features](#features) | [Architecture](#architecture) | [API](#api) | [Eval Pipeline](#evaluation-pipeline) | [Contributing](#contributing)

---

## Table of Contents

- [Why This Project](#why-this-project)
- [What Makes This Different](#what-makes-this-different)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Reference](#api-reference)
- [Evaluation Pipeline](#evaluation-pipeline)
- [Observability](#observability)
- [Guardrails](#guardrails)
- [Configuration](#configuration)
- [Contributing](#contributing)
- [License](#license)

## Why This Project

Most code analysis tools give you fragmented insights. Codebase Swarm deploys a team of specialized AI agents that collaborate to give you complete codebase intelligence:

- **Security Agent** finds vulnerabilities and generates proof-of-concept exploits
- **Performance Agent** predicts bottlenecks and estimates RPS limits
- **Tester Agent** identifies coverage gaps and generates missing tests
- **Architect Agent** maps call graphs and detects circular dependencies
- **Refactorer Agent** auto-generates fixes for all identified issues

Unlike traditional static analysis, Codebase Swarm uses **LLM + AST parsing + graph analysis** to understand intent, not just syntax.

## What Makes This Different (2026 Standards)

This project follows 2026 AI engineering production standards:

| Feature | Why It Matters |
|---------|---------------|
| **LangGraph orchestration** | Stateful, graph-based agent workflows with parallel execution |
| **LLM-powered analysis** | Agents use GPT-4 alongside regex for deeper understanding |
| **Eval pipeline** | Automated detection accuracy, precision/recall, and report quality scoring |
| **Observability** | Structured logging + LangSmith tracing for production monitoring |
| **Guardrails** | PII detection, input validation, output sanitization |
| **FastAPI async API** | Production-ready REST endpoint with rate limiting |
| **pyproject.toml** | Modern Python packaging (hatchling, Python 3.11+) |
| **CI/CD** | GitHub Actions with lint, type check, test matrix, and security scan |

## Key Features

### Analysis Capabilities

| Agent | What It Does | Output |
|-------|-------------|--------|
| Security | SQLi, XSS, hardcoded secrets, command injection, path traversal | CVE-style reports with PoC exploits |
| Performance | N+1 queries, blocking calls, nested loops, memory issues | RPS predictions with optimization patches |
| Tester | Coverage gap analysis, missing test generation | Test skeletons with 80%+ coverage path |
| Architect | Call graphs, circular dependencies, architecture violations | Mermaid diagrams with recommendations |
| Refactorer | Auto-generates patches for all issues | Git-ready diffs with before/after |

### Production Features

- **Eval Pipeline**: Automated accuracy scoring (precision, recall, F1) against known vulnerabilities
- **Observability**: Structured logging with `structlog`, LangSmith tracing integration
- **Guardrails**: PII detection, input validation, output sanitization
- **FastAPI API**: Async REST endpoint for integration into CI/CD pipelines
- **Parallel Execution**: Security and Performance agents run concurrently via LangGraph

## Architecture

```mermaid
graph TD
    A[FastAPI / CLI] --> B[LangGraph Orchestrator];
    B --> C[Architect Agent];
    B --> D[Security Agent];
    B --> E[Performance Agent];
    
    C --> F[Code Parser];
    C --> G[Call Graph Builder];
    
    D --> H[Regex Scanner];
    D --> I[LLM Analysis];
    
    E --> J[Static Analyzer];
    E --> K[LLM Analysis];
    
    C --> L[Shared State];
    D --> L;
    E --> L;
    
    L --> M[Tester Agent];
    M --> N[Refactorer Agent];
    N --> O[Synthesizer Node];
    O --> P[Report + Eval Pipeline];
    
    P --> Q[Guardrails];
    Q --> R[Sanitized Output];
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style P fill:#bfb,stroke:#333,stroke-width:2px
```

### Agent Execution Flow

```mermaid
graph LR
    Start --> Architect;
    Architect --> Security;
    Architect --> Performance;
    Security --> Tester;
    Performance --> Tester;
    Tester --> Refactorer;
    Refactorer --> Synthesizer;
    Synthesizer --> End;
    
    style Security fill:#ffcccc
    style Performance fill:#ffcccc
    style Synthesizer fill:#ccffcc
```

Security and Performance run **in parallel** after Architect completes.

## Installation

### From Source (Recommended)

```bash
git clone https://github.com/KunjShah01/codebase-swarm.git
cd codebase-swarm
pip install -e ".[all]"
```

### With API Support

```bash
pip install -e ".[api]"
```

### Docker

```bash
docker pull KunjShah01/codebase-swarm:latest
docker run -v $(pwd):/code -e OPENAI_API_KEY=sk-... KunjShah01/codebase-swarm /code
```

## Quick Start

### CLI Analysis

```bash
# Basic analysis
swarm /path/to/your/project

# Save report
swarm /path/to/project -o report.md

# Interactive mode
swarm --mode interactive
```

### Python API

```python
from swarm import LangGraphOrchestrator, Task

orchestrator = LangGraphOrchestrator()
task = Task(description="Analyze security", target="src/auth.py")
result = orchestrator.solve(task)

print(result["report"])
print(f"Found {len(result['security']['vulnerabilities'])} vulnerabilities")
```

### REST API

```bash
# Start the server
python -m swarm.api

# Analyze a project
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"target": "/path/to/project"}'
```

### Run Eval Pipeline

```python
from swarm import EvalRunner, LangGraphOrchestrator, Task

orchestrator = LangGraphOrchestrator()
task = Task(description="Full analysis", target="examples/sample_project")
result = orchestrator.solve(task)

eval_runner = EvalRunner()
eval_results = eval_runner.run_all(result)

print(f"Pass rate: {eval_results['overall_pass_rate']}")
for suite in eval_results["suites"]:
    print(f"  {suite['suite']}: {suite['pass_rate']:.0%}")
```

## API Reference

### `POST /analyze`

Run full codebase analysis.

**Request:**
```json
{
  "target": "/path/to/project",
  "agents": ["security", "performance"],
  "apply_fixes": false,
  "output_format": "markdown"
}
```

**Response:**
```json
{
  "status": "completed",
  "report": "# Analysis Report\n...",
  "security": {
    "vulnerabilities": [...],
    "risk_score": 7.5
  },
  "performance": {
    "bottlenecks": [...],
    "predictions": {"estimated_rps": 500}
  },
  "eval_results": {
    "overall_pass_rate": 0.85,
    "suites": [...]
  }
}
```

### `GET /health`

Health check with LLM availability status.

### `GET /metrics`

Pipeline performance metrics (timing, token usage, errors).

## Evaluation Pipeline

The eval pipeline automatically scores analysis quality:

### Security Detection Eval
- **Precision**: What fraction of detected vulnerabilities are real
- **Recall**: What fraction of known vulnerabilities were detected
- **F1 Score**: Harmonic mean of precision and recall
- **Severity Accuracy**: Are severity levels correct
- **False Positive Rate**: Are we flagging too many false positives

### Performance Detection Eval
- **Detection Recall**: Are known performance issues found

### Report Quality Eval
- **Section Coverage**: Does report include all required sections
- **Content Richness**: Does report have code blocks, bullet points, numbers
- **Report Length**: Is report substantive enough

### Known Vulnerability Ground Truth

Eval uses ground truth from `examples/sample_project/`:

| File | Known Vulnerabilities |
|------|----------------------|
| `auth.py` | SQL Injection (CWE-89), XSS (CWE-79) |
| `payment.py` | SQL Injection (CWE-89), Hardcoded API Key (CWE-798) |

## Observability

### Structured Logging

```python
from swarm.observability import setup_logging

setup_logging(log_level="INFO", json_output=True)
```

Logs include: agent name, step, duration, result keys, errors.

### LangSmith Tracing

```bash
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY=your-key
export LANGCHAIN_PROJECT=codebase-swarm
```

### Metrics

```python
from swarm.observability import metrics

metrics.record_agent_timing("security", 150.5)
metrics.record_tokens(2000)
print(metrics.get_summary())
```

## Guardrails

### Input Validation
- Path traversal detection
- Secrets file blocking (.env, credentials.json, id_rsa)
- Code size limits (500KB max)
- PII detection in code input

### Output Sanitization
- PII masking in reports (emails, SSNs, AWS keys, etc.)
- Harmful content filtering
- Secrets removal from output

```python
from swarm import GuardrailPipeline

gp = GuardrailPipeline()
result = gp.validate_input("src/auth.py", code_content)
if not result.passed:
    print(f"Violations: {result.violations}")
```

## Configuration

### Environment Variables

```bash
# LLM (required)
export OPENAI_API_KEY="sk-..."

# Optional: Ollama for local LLM
export OLLAMA_ENABLED=true
export OLLAMA_HOST=http://127.0.0.1:11434
export OLLAMA_MODEL=qwen3:30b

# Observability
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY="ls-..."

# Model selection
export OPENAI_MODEL="gpt-4o"
```

### Custom Rules (rules.yaml)

```yaml
architecture:
  forbidden_patterns:
    - pattern: "api/.*\\.py"
      forbidden_imports: ["database", "models"]
      severity: "error"
  max_function_length: 50

security:
  custom_vulnerabilities:
    - name: "Internal API Key"
      pattern: 'internal_api_key\s*=\s*["\'][^"\']+["\']'
      severity: "high"
```

## Project Structure

```
codebase-swarm/
├── swarm/
│   ├── __init__.py              # Public API exports
│   ├── config.py                # Pydantic-settings config
│   ├── models.py                # Pydantic v2 data models
│   ├── orchestrator.py          # Legacy sequential orchestrator
│   ├── orchestrator_langgraph.py # LangGraph stateful orchestrator
│   ├── evals.py                 # Evaluation pipeline
│   ├── guardrails.py            # Safety and PII detection
│   ├── observability.py         # Logging, tracing, metrics
│   ├── api.py                   # FastAPI REST server
│   ├── agents/
│   │   ├── base_agent.py
│   │   ├── architect.py
│   │   ├── security.py          # LLM + regex hybrid
│   │   ├── performance.py       # LLM + regex hybrid
│   │   ├── tester.py
│   │   └── refactorer.py
│   ├── llms/
│   │   ├── llm_provider.py
│   │   └── ollama_client.py
│   └── tools/
│       ├── code_parser.py
│       ├── call_graph.py
│       ├── security_scanner.py
│       ├── performance_analyzer.py
│       ├── test_generator.py
│       └── parsers/
├── tests/
│   ├── test_security_agent.py
│   ├── test_performance_agent.py
│   ├── test_guardrails.py
│   ├── test_evals.py
│   ├── test_observability.py
│   └── test_config_models.py
├── examples/
│   └── sample_project/           # Known vulnerable code for eval ground truth
├── .github/workflows/ci.yml     # CI/CD pipeline
├── pyproject.toml                # Modern Python packaging
├── requirements.txt
└── README.md
```

## Roadmap

### v0.2.0 (Current)
- [x] LangGraph orchestration
- [x] LLM-powered analysis
- [x] Eval pipeline
- [x] Observability (structlog + LangSmith)
- [x] Guardrails (PII, input validation)
- [x] FastAPI async API
- [x] pyproject.toml packaging
- [x] Comprehensive test suite
- [x] GitHub Actions CI/CD

### v0.3.0 (Next)
- [ ] Hybrid RAG with reranking for code context
- [ ] GitHub Action for PR comments
- [ ] VS Code extension
- [ ] Multi-repo analysis
- [ ] Custom agent SDK

## Contributing

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run linting
ruff check swarm/
ruff format swarm/

# Type checking
mypy swarm/ --ignore-missing-imports
```

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- [LangChain](https://github.com/langchain-ai/langchain) - LLM framework
- [LangGraph](https://github.com/langchain-ai/langgraph) - Stateful agent orchestration
- [FastAPI](https://github.com/tiangolo/fastapi) - Async API framework
- [Pydantic](https://github.com/pydantic/pydantic) - Data validation
- [Rich](https://github.com/Textualize/rich) - Beautiful CLI output
- [structlog](https://github.com/hynek/structlog) - Structured logging
