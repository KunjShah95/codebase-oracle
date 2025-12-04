from swarm.models import Agent, Task, AgentMessage
from swarm.agents.architect import ArchitectAgent
from swarm.agents.security import SecurityAgent
from swarm.agents.performance import PerformanceAgent
from swarm.agents.tester import TesterAgent
from swarm.agents.refactorer import RefactorerAgent
from swarm.tools.code_parser import CodeParser
from swarm.tools.call_graph import CallGraphBuilder
from swarm.tools.security_scanner import SecurityScanner
from swarm.tools.performance_analyzer import PerformanceAnalyzer
from swarm.tools.test_generator import TestGenerator
from typing import Dict, List, Any
import os

class SwarmOrchestrator:
    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.tools = {}
        self.shared_state = {}
        
        # Initialize agents
        self.agents = {
            "architect": ArchitectAgent(),
            "security": SecurityAgent(),
            "performance": PerformanceAgent(),
            "tester": TesterAgent(),
            "refactorer": RefactorerAgent()
        }
        
        # Initialize tools
        self.tools = {
            "code_parser": CodeParser(),
            "call_graph_builder": CallGraphBuilder(),
            "security_scanner": SecurityScanner(),
            "performance_analyzer": PerformanceAnalyzer(),
            "test_generator": TestGenerator()
        }
        
        # Give agents access to tools
        for agent in self.agents.values():
            agent.get_tool = self.get_tool
    
    def get_tool(self, tool_name: str):
        return self.tools.get(tool_name)
    
    def solve(self, task: Task) -> Dict[str, Any]:
        target = task.target
        
        # Step 1: Architect maps the structure
        print("🏗️  Architect: Analyzing architecture...")
        architecture = self.agents["architect"].execute(task, self.shared_state)
        self.shared_state["architecture"] = architecture
        
        # Step 2: Security scans for vulnerabilities
        print("🔒 Security: Scanning for vulnerabilities...")
        security_context = {"code": self._get_code_from_target(target)}
        security_result = self.agents["security"].execute(task, security_context)
        self.shared_state["vulnerabilities"] = security_result
        
        # Step  3: Performance analyzes bottlenecks
        print("⚡ Performance: Analyzing performance...")
        performance_context = {"code": self._get_code_from_target(target)}
        performance_result = self.agents["performance"].execute(task, performance_context)
        self.shared_state["performance"] = performance_result
        
        # Step 4: Tester analyzes test coverage
        print("🧪 Tester: Analyzing test coverage...")
        tester_context = {"code": self._get_code_from_target(target)}
        tester_result = self.agents["tester"].execute(task, tester_context)
        self.shared_state["testing"] = tester_result
        
        # Step 5: Refactorer generates fixes
        print("🔧 Refactorer: Generating fixes...")
        issues = []
        if security_result["vulnerabilities"]:
            issues.extend(security_result["vulnerabilities"])
        if performance_result["bottlenecks"]:
            issues.extend(performance_result["bottlenecks"])
        if tester_result["test_gaps"]:
            issues.extend(tester_result["test_gaps"])
        
        refactorer_context = {"issues": issues}
        refactorer_result = self.agents["refactorer"].execute(task, refactorer_context)
        self.shared_state["fixes"] = refactorer_result
        
        # Step 6: Synthesize final report
        print("📊 Synthesizing final report...")
        report = self._synthesize_report()
        
        return {
            "report": report,
            "architecture": architecture,
            "security": security_result,
            "performance": performance_result,
            "testing": tester_result,
            "fixes": refactorer_result,
            "patch": refactorer_result.get("patch", "")
        }
    
    def _get_code_from_target(self, target: str) -> str:
        try:
            if os.path.isfile(target):
                with open(target, 'r', encoding='utf-8') as f:
                    return f.read()
            elif os.path.isdir(target):
                # Collect all Python files from directory
                all_code = []
                for root, dirs, files in os.walk(target):
                    # Skip hidden directories and common non-source dirs
                    dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'venv', 'env']]
                    for file in sorted(files):
                        if file.endswith('.py'):
                            file_path = os.path.join(root, file)
                            try:
                                with open(file_path, 'r', encoding='utf-8') as f:
                                    rel_path = os.path.relpath(file_path, target)
                                    all_code.append(f"# File: {rel_path}\n{f.read()}\n")
                            except (PermissionError, OSError):
                                continue
                return "\n".join(all_code) if all_code else ""
        except (PermissionError, OSError) as e:
            print(f"Warning: Could not read target {target}: {e}")
        return ""
    
    def _synthesize_report(self) -> str:
        report = "# 🐝 Codebase Swarm Analysis Report\n\n"
        
        # Architecture section
        arch = self.shared_state.get("architecture", {})
        report += "## 🏗️ Architecture Analysis\n\n"
        report += f"- **Total Functions**: {len(arch.get('functions', []))}\n"
        report += f"- **Total Classes**: {len(arch.get('classes', []))}\n"
        report += f"- **Critical Paths**: {len(arch.get('critical_paths', []))}\n"
        if arch.get("recommendations"):
            report += "- **Recommendations**:\n"
            for rec in arch["recommendations"]:
                report += f"  - {rec}\n"
        report += "\n"
        
        # Security section
        sec = self.shared_state.get("security", {})
        report += "## 🔒 Security Analysis\n\n"
        vulns = sec.get("vulnerabilities", [])
        report += f"- **Vulnerabilities Found**: {len(vulns)}\n"
        if vulns:
            critical = sum(1 for v in vulns if v["severity"] == "critical")
            high = sum(1 for v in vulns if v["severity"] == "high")
            report += f"  - Critical: {critical}\n"
            report += f"  - High: {high}\n"
            report += f"- **Risk Score**: {sec.get('risk_score', 0)}/10\n"
        report += "\n"
        
        # Performance section
        perf = self.shared_state.get("performance", {})
        report += "## ⚡ Performance Analysis\n\n"
        bottlenecks = perf.get("bottlenecks", [])
        report += f"- **Bottlenecks Found**: {len(bottlenecks)}\n"
        if bottlenecks:
            critical = sum(1 for b in bottlenecks if b["severity"] == "critical")
            report += f"  - Critical: {critical}\n"
            predictions = perf.get("predictions", {})
            report += f"- **Estimated RPS**: {predictions.get('estimated_rps', 'Unknown')}\n"
            report += f"- **Failure Mode**: {predictions.get('failure_mode', 'Unknown')}\n"
        report += "\n"
        
        # Testing section
        test = self.shared_state.get("testing", {})
        report += "## 🧪 Testing Analysis\n\n"
        coverage = test.get("coverage", {})
        report += f"- **Coverage**: {coverage.get('coverage_percentage', 0)}%\n"
        report += f"- **Test Gaps**: {len(test.get('test_gaps', []))}\n"
        if test.get("generated_tests"):
            report += f"- **Generated Tests**: {len(test['generated_tests'])}\n"
        report += "\n"
        
        # Fixes section
        fixes = self.shared_state.get("fixes", {})
        report += "## 🔧 Generated Fixes\n\n"
        if fixes.get("fixes"):
            report += f"- **Total Fixes**: {len(fixes['fixes'])}\n"
            for fix in fixes["fixes"]:
                report += f"  - {fix.get('issue', 'Unknown issue')}\n"
        if fixes.get("improvements"):
            report += f"- **Improvements**: {len(fixes['improvements'])}\n"
        report += "\n"
        
        # Mermaid diagram
        if arch.get("diagram"):
            report += "## 📊 Architecture Diagram\n\n"
            report += "```mermaid\n"
            report += arch["diagram"]
            report += "```\n\n"
        
        # Recommendations
        report += "## 💡 Recommendations\n\n"
        report += "1. **Immediate Actions**:\n"
        report += "   - Address all critical security vulnerabilities\n"
        report += "   - Fix blocking calls in async functions\n"
        report += "   - Add tests for error handling paths\n\n"
        report += "2. **Short-term**:\n"
        report += "   - Increase test coverage to 80%+\n"
        report += "   - Optimize N+1 queries\n"
        report += "   - Refactor large functions\n\n"
        report += "3. **Long-term**:\n"
        report += "   - Implement continuous security scanning\n"
        report += "   - Set up performance monitoring\n"
        report += "   - Add property-based testing\n\n"
        
        # Patch info
        if fixes.get("patch"):
            report += "## 📝 Patch Available\n\n"
            report += "A patch file has been generated with all fixes.\n\n"
            report += "To apply: `git apply fixes.patch`\n"
            report += "To rollback: `git checkout -- .`\n\n"
        
        return report
