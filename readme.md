# Codebase Swarm

![Codebase Swarm Banner](https://img.shields.io/badge/Codebase-Swarm-orange?style=for-the-badge&logo=python)

## A Multi-Agent AI System for Comprehensive Code Analysis

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![OpenAI](https://img.shields.io/badge/OpenAI-412991?logo=openai&logoColor=white)](https://openai.com/)

[Quick Start](#quick-start)
• [Features](#key-features)
• [Architecture](#architecture)
• [Usage Examples](#usage-examples)
 • [Contributing](#contributing)

---

## Table of Contents

- [Why I Created This](#why-i-created-this)
- [What is Codebase Swarm?](#what-is-codebase-swarm)
- [Problems It Solves](#problems-it-solves)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Examples](#usage-examples)
- [The Agents](#the-agents)
- [Sample Output](#sample-output)
- [Advanced Configuration](#advanced-configuration)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

## Why I Created This

As a developer, I was tired of juggling 10 different tools to understand my codebase:

Security: Bandit, Snyk, Semgrep

Performance: Profilers, linters, manual code review

Testing: Coverage.py, pytest, mutation testing

Architecture: Graphviz, manual tracing, whiteboard sessions

Refactoring: IDE hints, gut feelings, Stack Overflow

Each tool gave me fragmented insights, but none understood the big picture. I wanted something that could:

Think holistically about my codebase like a senior architect

Connect the dots between security, performance, and design

Generate actual fixes, not just warnings

Learn and adapt to my team's specific patterns

So I built Codebase Swarm—a team of AI agents that collaborate to give you complete codebase intelligence in one place.

## What is Codebase Swarm?

Codebase Swarm is a multi-agent AI system that analyzes your codebase using specialized AI agents working together. Think of it as hiring a team of expert consultants (security auditor, performance engineer, test architect, etc.) who:

Collaborate to solve complex problems
Specialize in their domain but understand the big picture
Generate actionable fixes with proof-of-concept exploits
Visualize your architecture in real-time
Predict issues before they hit production
Unlike traditional static analysis tools, Codebase Swarm uses LLMs + AST parsing + Graph analysis to understand intent, not just syntax.

## Problems It Solves

1. "I have 50 security warnings, which ones actually matter?"
Problem: Traditional tools flood you with false positives.

Solution: Security Agent generates proof-of-concept exploits and ranks by actual risk, not just pattern matching.

2."Will this code scale to 1000 RPS?"
Problem: Performance issues only appear in production.

Solution: Performance Agent simulates load and predicts bottlenecks with estimated RPS limits.

3."What tests should I write?"
Problem: 40% test coverage, but which 40% matters?

Solution: Tester Agent maps critical paths and generates targeted tests for untested error handling.

4."If I change this function, what breaks?"
Problem: Fear of refactoring due to unknown dependencies.

Solution: Architect Agent builds a call graph and shows exact impact of changes.

5."How do I fix this vulnerability?"
Problem: Tools tell you what's wrong, but not how to fix it.

Solution: Refactorer Agent generates ready-to-apply patches with before/after code.

## Key Features

| Feature | Description | Impact |
|---------|-------------|--------|
| 🔒 Security Agent | Finds SQLi, XSS, hardcoded secrets with exploits | Prevents breaches before deployment |
| ⚡ Performance Agent | Predicts RPS limits, detects N+1 queries, blocking calls | Scales confidently |
| 🧪 Tester Agent | Identifies coverage gaps, generates missing tests | Reaches 80%+ coverage efficiently |
| 🏗️ Architect Agent | Maps call graphs, detects circular dependencies | Refactors safely |
| 🔧 Refactorer Agent | Auto-generates patches for all issues | Fixes in minutes, not hours |
| 🕸️ Interactive Graphs | D3.js call graph with clickable nodes | Visualize architecture |
| 📊 Risk Scoring | 0-10 risk scores per category | Prioritize work |
| 📝 Git Integration | Analyzes commit history, generates patches | Seamless workflow |
| 🎯 Custom Rules | YAML-based architecture rules | Enforce team standards |
| 🌐 Multi-language | Python + extendable to JS/TS, Go, Rust | Polyglot support |

## Architecture

```mermaid
graph TD
    A[User CLI/Streamlit] --> B[Swarm Orchestrator];
    B --> C[Architect Agent];
    B --> D[Security Agent];
    B --> E[Performance Agent];
    B --> F[Tester Agent];
    B --> G[Refactorer Agent];
    
    C --> H[Call Graph Builder];
    C --> I[Import Analyzer];
    
    D --> J[Security Scanner];
    D --> K[Exploit Generator];
    
    E --> L[Performance Analyzer];
    E --> M[Complexity Profiler];
    
    F --> N[Test Generator];
    F --> O[Coverage Analyzer];
    
    G --> P[Patch Generator];
    G --> Q[AST Transformer];
    
    H --> R[Shared State];
    J --> R;
    L --> R;
    N --> R;
    P --> R;
    
    R --> S[Final Report];
    P --> T[fixes.patch];
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style S fill:#bfb,stroke:#333,stroke-width:2px
```

## Installation

### Option 1: From PyPI (Recommended)

```bash
pip install codebase-swarm
```

### Option 2: From Source

```bash
git clone https://github.com/KunjShah01/codebase-swarm.git
cd codebase-swarm
pip install -r requirements.txt
python setup.py install
```

### Option 3: Docker

```bash
docker pull KunjShah01/codebase-swarm:latest
docker run -v $(pwd):/code KunjShah01/codebase-swarm /code
```

## Quick Start

### 30-Second Test

```bash
# Run on the included sample project
swarm examples/sample_project --output report.md

# Apply fixes automatically
swarm examples/sample_project --apply-fixes
```

### 2-Minute Deep Dive

```bash
# Interactive CLI with beautiful UI
swarm --mode interactive

# Or launch Streamlit dashboard
streamlit run streamlit_app.py
```

## Usage Examples

### CLI Mode

```bash
# Basic analysis
swarm /path/to/your/project

# Save report
swarm /path/to/project -o security_report.md

# Security only
swarm /path/to/project --agents security

# Auto-fix critical issues
swarm /path/to/project --apply-fixes --severity critical
```

### Streamlit Mode

```bash
# Launch web interface
streamlit run streamlit_app.py -- --target /path/to/project
```

### Python API

```python
from swarm.orchestrator import SwarmOrchestrator
from swarm.models import Task

# Initialize
orchestrator = SwarmOrchestrator()

# Create task
task = Task(
    description="Find security issues in auth module",
    target="src/auth.py"
)

# Run analysis
result = orchestrator.solve(task)

# Access results
print(f"Found {len(result['security']['vulnerabilities'])} vulnerabilities")
print(f"Generated {len(result['fixes']['fixes'])} fixes")
```

## The Agents

### 🔒 Security Agent

Expertise: OWASP Top 10, cryptography, secure coding  
Tools: Static analyzer, pattern matcher, exploit generator  
Output: CVE-style reports with PoC exploits

```python
# Example: Finds and exploits SQL injection
vulnerability = {
    "type": "SQL Injection",
    "cwe": "CWE-89",
    "severity": "critical",
    "exploit": {
        "payload": "' OR '1'='1'; DROP TABLE users; --",
        "impact": "Complete database compromise",
        "proof_of_concept": "python exploit.py --url http://target.com/login"
    }
}
```

### ⚡ Performance Agent

Expertise: Algorithms, concurrency, database optimization  
Tools: Profiler, complexity analyzer, load simulator  
Output: RPS predictions with optimization patches

```python
# Example: Predicts scaling limit
prediction = {
    "estimated_rps": 500,
    "bottleneck_at": "3 critical bottlenecks",
    "failure_mode": "Database connection pool exhaustion",
    "scaling_limit": "Will fail at ~1000 RPS"
}
```

### 🧪 Tester Agent

Expertise: TDD, pytest, test doubles  
Tools: Coverage analyzer, test generator, mutation tester  
Output: Missing tests with 80%+ coverage path

```python
# Example: Generates missing test
generated_test = """
def test_process_payment_raises_on_invalid_amount():
    with pytest.raises(ValueError):
        process_payment(user_id=1, amount=-100)
"""
```

### 🏗️ Architect Agent

Expertise: Design patterns, clean architecture, scalability  
Tools: Call graph builder, import analyzer, dependency mapper

```mermaid
graph TD
    A[API Layer] --> B[Service Layer];
    B --> C[Database Layer];
    A -.-> C;  # Violation!
```

### 🔧 Refactorer Agent

Expertise: Refactoring, code style, modern Python  
Tools: AST transformer, code generator, patch applier  
Output: Git-ready patches with before/after

```diff
- query = f"SELECT * FROM users WHERE id = {user_id}"
+ query = "SELECT * FROM users WHERE id = ?"
+ cursor.execute(query, (user_id,))
```

## Sample Output

### CLI Report

```text
🐝 CODEBASE SWARM ANALYSIS
═══════════════════════════════════════════════════════════

🏗️ Architecture: 47 functions, 12 classes
🔒 Security: 3 critical, 5 high, 2 medium vulnerabilities
⚡ Performance: 2 critical bottlenecks (estimated RPS: 500)
🧪 Testing: 45% coverage, 8 test gaps identified
🔧 Fixes: 18 auto-generated patches ready

🚨 CRITICAL ISSUES:
   • SQL Injection in auth.py:42
   • Blocking call in payment.py:67
   • N+1 query in orders.py:23

📊 Risk Score: 7.2/10 (High Risk)
```

### Streamlit Dashboard

```diff
diff --git a/src/auth.py b/src/auth.py
--- a/src/auth.py
+++ b/src/auth.py
@@ -42,7 +42,8 @@ def authenticate(username, password):
-    query = f"SELECT * FROM users WHERE username = '{username}'"
-    result = db.execute(query)
+    query = "SELECT * FROM users WHERE username = ?"
+    result = db.execute(query, (username,))
     
     if result:
         return User(**result)
```

## Advanced Configuration

### Custom Rules (swarm.yaml)

```yaml
# Architecture rules
architecture:
  forbidden_patterns:
    - pattern: "api/.*\\.py"
      forbidden_imports: ["database", "models"]
      severity: "error"
  
  max_function_length: 50
  max_class_methods: 10

# Security rules
security:
  custom_vulnerabilities:
    - name: "Internal API Key"
      pattern: 'internal_api_key\s*=\s*["\'][^"\']+["\']'
      severity: "high"

# Performance thresholds
performance:
  max_complexity: 10
  min_rps_threshold: 1000
```

### Environment Variables

```bash
export OPENAI_API_KEY="sk-..."
export SWARM_CONFIG="swarm.yaml"
export SWARM_OUTPUT_DIR="./reports"
export SWARM_AUTO_APPLY="false"
```

## Roadmap

Q2 2025  
GitHub Action - Automated PR comments  
VS Code Extension - Real-time analysis in IDE  
JavaScript/TypeScript Support - Full AST parsing  
Enterprise SSO - SAML/OAuth integration  

Q3 2025  
Machine Learning Model - Custom bug prediction  
Cloud Cost Estimator - AWS/GCP cost analysis  
Interactive Playground - Fix vulnerabilities in-browser  
Team Dashboard - Organization-wide metrics  

Q4 2025  
Self-Healing Mode - Auto-fix on commit  
Multi-repo Analysis - Microservices architecture view  
Custom Agent SDK - Build your own agents  
Enterprise Edition - On-premise deployment  

## Contributing

We love contributions! Here's how to help:

### Quick Start for Contributors

```bash
git clone https://github.com/KunjShah01/codebase-swarm.git
cd codebase-swarm
pip install -r requirements-dev.txt
pre-commit install
```

### Adding a New Agent

```python
# Create swarm/agents/custom_agent.py
from swarm.agents.base_agent import BaseAgent

class CustomAgent(BaseAgent):
    def execute(self, task, context):
        # Your logic here
        return {"custom_metric": 42}
```

### Running Tests

```bash
pytest tests/ --cov=swarm --cov-report=html
```

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

OpenAI - GPT-4 for agent intelligence  
Tree-sitter - Blazing-fast AST parsing  
Rich - Beautiful CLI interfaces  
Streamlit - Interactive dashboards  
All contributors - Making this better every day

## Support

Discord: Join our community  
GitHub Issues: Report bugs  
Documentation: Full docs  
Email: [kunjkshahdeveloper@gmail.com](mailto:kunjkshahdeveloper@gmail.com)

## About

Because your codebase deserves a team of experts
