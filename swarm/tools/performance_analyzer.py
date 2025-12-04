import re
from typing import Dict, List, Any

class PerformanceAnalyzer:
    def __init__(self):
        self.bottleneck_patterns = {
            "n_plus_one": [
                r'for.*in.*:\n\s*(.*\.filter\(|.*\.query\(|.*\.get\()'
            ],
            "blocking_in_async": [
                r'time\.sleep\(',
                r'requests\.get\(',
                r'requests\.post\(',
                r'open\('
            ],
            "nested_loops": [
                r'for.*in.*:\n\s*for.*in.*:'
            ]
        }
    
    def analyze(self, code: str, filepath: str = "") -> List[Dict[str, Any]]:
        bottlenecks = []
        
        for bottleneck_type, patterns in self.bottleneck_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, code, re.MULTILINE)
                
                for match in matches:
                    line_num = code[:match.start()].count('\n') + 1
                    bottlenecks.append({
                        "type": self._get_bottleneck_name(bottleneck_type),
                        "severity": self._get_severity(bottleneck_type),
                        "line": line_num,
                        "file": filepath,
                        "code": match.group(),
                        "explanation": self._get_explanation(bottleneck_type),
                        "impact": self._get_impact(bottleneck_type),
                        "recommendation": self._get_recommendation(bottleneck_type)
                    })
        
        return bottlenecks
    
    def _get_bottleneck_name(self, bottleneck_type: str) -> str:
        names = {
            "n_plus_one": "N+1 Query",
            "blocking_in_async": "Blocking Call in Async Function",
            "nested_loops": "Nested Loops (O(n²) complexity)"
        }
        return names.get(bottleneck_type, "Performance Issue")
    
    def _get_severity(self, bottleneck_type: str) -> str:
        severities = {
            "n_plus_one": "high",
            "blocking_in_async": "critical",
            "nested_loops": "medium"
        }
        return severities.get(bottleneck_type, "medium")
    
    def _get_explanation(self, bottleneck_type: str) -> str:
        explanations = {
            "n_plus_one": "Database query inside loop causes N+1 query problem",
            "blocking_in_async": "Blocking call will halt the event loop",
            "nested_loops": "Nested loops have quadratic time complexity"
        }
        return explanations.get(bottleneck_type, "Potential performance bottleneck")
    
    def _get_impact(self, bottleneck_type: str) -> str:
        impacts = {
            "n_plus_one": "O(n) database calls instead of O(1)",
            "blocking_in_async": "Entire application becomes unresponsive",
            "nested_loops": "Performance degrades exponentially with input size"
        }
        return impacts.get(bottleneck_type, "Performance degradation")
    
    def _get_recommendation(self, bottleneck_type: str) -> str:
        recommendations = {
            "n_plus_one": "Use select_related() or prefetch_related() to fetch related data in one query",
            "blocking_in_async": "Use async equivalent (aiohttp, aiofiles, etc.)",
            "nested_loops": "Consider using dictionaries/sets for O(1) lookup or optimize algorithm"
        }
        return recommendations.get(bottleneck_type, "Further optimization needed")
