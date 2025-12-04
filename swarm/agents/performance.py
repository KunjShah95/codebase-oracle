from swarm.agents.base_agent import BaseAgent
from swarm.models import Task
from typing import Dict, Any, List
import re
import time

class PerformanceAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Performance",
            role="Predicts bottlenecks and optimizes",
            tools=["profiler", "complexity_analyzer", "load_simulator"],
            expertise=["algorithms", "concurrency", "database_optimization"]
        )
    
    def execute(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        target = task.target
        
        # Get code
        if "code" in context:
            code = context["code"]
        else:
            parser = self.get_tool("code_parser")
            code = parser.parse_file(target)
        
        # Analyze performance
        bottlenecks = []
        
        # N+1 query detection
        n1_queries = self._detect_n_plus_one_queries(code)
        bottlenecks.extend(n1_queries)
        
        # Blocking calls in async functions
        blocking_calls = self._detect_blocking_calls(code)
        bottlenecks.extend(blocking_calls)
        
        # Algorithmic complexity issues
        complexity_issues = self._analyze_complexity(code)
        bottlenecks.extend(complexity_issues)
        
        # Generate performance predictions
        predictions = self._generate_performance_predictions(bottlenecks)
        
        return {
            "bottlenecks": bottlenecks,
            "predictions": predictions,
            "risk_score": self._calculate_performance_risk(bottlenecks),
            "optimizations": self._generate_optimizations(bottlenecks)
        }
    
    def _detect_n_plus_one_queries(self, code: str) -> list:
        # Look for loops with database queries
        pattern = r'for.*in.*:\n\s*(.*\.filter\(|.*\.query\(|.*\.get\()'
        
        bottlenecks = []
        matches = re.finditer(pattern, code, re.MULTILINE)
        
        for match in matches:
            line_num = code[:match.start()].count('\n') + 1
            bottlenecks.append({
                "type": "N+1 Query",
                "severity": "high",
                "line": line_num,
                "code": match.group(),
                "explanation": "Database query inside loop causes N+1 query problem",
                "impact": "O(n) database calls instead of O(1)",
                "recommendation": "Use select_related() or prefetch_related() to fetch related data in one query"
            })
        
        return bottlenecks
    
    def _detect_blocking_calls(self, code: str) -> list:
        # Look for blocking calls in async functions
        if "async def" not in code:
            return []
        
        blocking_patterns = [
            r'time\.sleep\(',
            r'requests\.get\(',
            r'requests\.post\(',
            r'open\(',
            r'read\('
        ]
        
        bottlenecks = []
        for pattern in blocking_patterns:
            matches = re.finditer(pattern, code)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                bottlenecks.append({
                    "type": "Blocking Call in Async Function",
                    "severity": "critical",
                    "line": line_num,
                    "code": match.group(),
                    "explanation": "Blocking call will halt the event loop",
                    "impact": "Entire application becomes unresponsive",
                    "recommendation": "Use async equivalent (aiohttp, aiofiles, etc.)"
                })
        
        return bottlenecks
    
    def _analyze_complexity(self, code: str) -> list:
        bottlenecks = []
        
        # Check for nested loops
        nested_loop_pattern = r'for.*in.*:\n\s*for.*in.*:'
        matches = re.finditer(nested_loop_pattern, code)
        
        for match in matches:
            line_num = code[:match.start()].count('\n') + 1
            bottlenecks.append({
                "type": "Nested Loops (O(n²) complexity)",
                "severity": "medium",
                "line": line_num,
                "code": match.group(),
                "explanation": "Nested loops have quadratic time complexity",
                "impact": "Performance degrades exponentially with input size",
                "recommendation": "Consider using dictionaries/sets for O(1) lookup or optimize algorithm"
            })
        
        # Check for recursive functions without base case
        if "def " in code and "return" in code:
            # Simple heuristic: count recursive calls
            func_name = re.search(r'def (\w+)\(', code)
            if func_name:
                func_name = func_name.group(1)
                recursive_calls = len(re.findall(rf'{func_name}\(', code))
                if recursive_calls > 1:
                    bottlenecks.append({
                        "type": "Potential Infinite Recursion",
                        "severity": "critical",
                        "line": code.find(f"def {func_name}"),
                        "code": f"def {func_name}(...)",
                        "explanation": "Recursive function may not have proper base case",
                        "impact": "Stack overflow crash",
                        "recommendation": "Add explicit base case and depth limiting"
                    })
        
        return bottlenecks
    
    def _generate_performance_predictions(self, bottlenecks: list) -> Dict[str, Any]:
        if not bottlenecks:
            return {
                "estimated_rps": 10000,
                "bottleneck_at": "No bottlenecks detected",
                "failure_mode": "None"
            }
        
        # Simple prediction model
        critical_count = sum(1 for b in bottlenecks if b["severity"] == "critical")
        high_count = sum(1 for b in bottlenecks if b["severity"] == "high")
        
        if critical_count > 0:
            estimated_rps = 100
            bottleneck_at = f"{critical_count} critical bottlenecks"
            failure_mode = "Application crash under load"
        elif high_count > 3:
            estimated_rps = 500
            bottleneck_at = f"{high_count} high-severity bottlenecks"
            failure_mode = "Severe performance degradation"
        else:
            estimated_rps = 2000
            bottleneck_at = f"{len(bottlenecks)} minor bottlenecks"
            failure_mode = "Slower response times"
        
        return {
            "estimated_rps": estimated_rps,
            "bottleneck_at": bottleneck_at,
            "failure_mode": failure_mode,
            "scaling_limit": f"Will fail at approximately {estimated_rps * 2} RPS"
        }
    
    def _calculate_performance_risk(self, bottlenecks: list) -> float:
        if not bottlenecks:
            return 0.0
        
        severity_scores = {"critical": 10, "high": 5, "medium": 2, "low": 1}
        total_score = sum(severity_scores.get(b["severity"], 0) for b in bottlenecks)
        
        return min(total_score / len(bottlenecks), 10.0)
    
    def _generate_optimizations(self, bottlenecks: list) -> List[Dict[str, Any]]:
        optimizations = []
        
        for bottleneck in bottlenecks:
            b_type = bottleneck["type"]
            
            if "N+1 Query" in b_type:
                optimizations.append({
                    "priority": "high",
                    "file": bottleneck.get("file", "unknown"),
                    "line": bottleneck["line"],
                    "current_code": bottleneck["code"],
                    "optimized_code": self._optimize_n1_query(bottleneck),
                    "expected_improvement": "100-1000x faster for large datasets"
                })
            
            elif "Blocking Call" in b_type:
                optimizations.append({
                    "priority": "critical",
                    "file": bottleneck.get("file", "unknown"),
                    "line": bottleneck["line"],
                    "current_code": bottleneck["code"],
                    "optimized_code": self._optimize_blocking_call(bottleneck),
                    "expected_improvement": "10-100x better concurrency"
                })
            
            elif "Nested Loops" in b_type:
                optimizations.append({
                    "priority": "medium",
                    "file": bottleneck.get("file", "unknown"),
                    "line": bottleneck["line"],
                    "current_code": bottleneck["code"],
                    "optimized_code": self._optimize_nested_loops(bottleneck),
                    "expected_improvement": "10-100x faster for large inputs"
                })
        
        return optimizations
    
    def _optimize_n1_query(self, bottleneck: Dict[str, Any]) -> str:
        # Generate optimized code
        return """# Use prefetch_related to fetch all related data in one query
users = User.objects.prefetch_related('orders').all()
for user in users:
    # No additional query needed
    orders = user.orders.all()
"""
    
    def _optimize_blocking_call(self, bottleneck: Dict[str, Any]) -> str:
        return """# Use async equivalent
import aiohttp

async with aiohttp.ClientSession() as session:
    async with session.get(url) as response:
        data = await response.json()
"""
    
    def _optimize_nested_loops(self, bottleneck: Dict[str, Any]) -> str:
        return """# Use dictionary for O(1) lookup
lookup = {item.id: item for item in items}
result = [lookup[id] for id in ids if id in lookup]
"""
