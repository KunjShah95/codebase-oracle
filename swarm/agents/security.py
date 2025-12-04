from swarm.agents.base_agent import BaseAgent
from swarm.models import Task
from typing import Dict, Any
import re

class SecurityAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Security",
            role="Finds vulnerabilities and exploits",
            tools=["static_analyzer", "pattern_matcher", "exploit_generator"],
            expertise=["owasp", "cryptography", "secure_coding"]
        )
    
    def execute(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        target = task.target
        
        # Get code from context or parse it
        if "code" in context:
            code = context["code"]
        else:
            parser = self.get_tool("code_parser")
            code = parser.parse_file(target)
        
        # Scan for vulnerabilities
        vulnerabilities = []
        
        # SQL Injection patterns
        sql_vulns = self._scan_sql_injection(code)
        vulnerabilities.extend(sql_vulns)
        
        # Hardcoded secrets
        secret_vulns = self._scan_hardcoded_secrets(code)
        vulnerabilities.extend(secret_vulns)
        
        # XSS patterns
        xss_vulns = self._scan_xss(code)
        vulnerabilities.extend(xss_vulns)
        
        # Generate exploits for critical vulnerabilities
        exploits = []
        for vuln in vulnerabilities:
            if vuln["severity"] == "critical":
                exploit = self._generate_exploit(vuln)
                exploits.append(exploit)
        
        return {
            "vulnerabilities": vulnerabilities,
            "exploits": exploits,
            "risk_score": self._calculate_risk_score(vulnerabilities),
            "recommendations": self._generate_security_recommendations(vulnerabilities)
        }
    
    def _scan_sql_injection(self, code: str) -> list:
        patterns = [
            r'f".*SELECT.*\{.*\}',
            r'\.format\(.*SELECT',
            r'%.*SELECT.*%',
            r'execute\(".*%s'
        ]
        
        vulnerabilities = []
        for pattern in patterns:
            matches = re.finditer(pattern, code, re.IGNORECASE)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                vulnerabilities.append({
                    "type": "SQL Injection",
                    "cwe": "CWE-89",
                    "severity": "critical",
                    "line": line_num,
                    "code": match.group(),
                    "explanation": "User input directly concatenated into SQL query"
                })
        
        return vulnerabilities
    
    def _scan_hardcoded_secrets(self, code: str) -> list:
        patterns = {
            "API Key": r'api_key\s*=\s*["\'][^"\']{10,}["\']',
            "Password": r'password\s*=\s*["\'][^"\']{6,}["\']',
            "Secret": r'secret\s*=\s*["\'][^"\']{10,}["\']',
            "Token": r'token\s*=\s*["\'][^"\']{10,}["\']'
        }
        
        vulnerabilities = []
        for secret_type, pattern in patterns.items():
            matches = re.finditer(pattern, code, re.IGNORECASE)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                vulnerabilities.append({
                    "type": f"Hardcoded {secret_type}",
                    "cwe": "CWE-798",
                    "severity": "high",
                    "line": line_num,
                    "code": match.group(),
                    "explanation": f"{secret_type} should be stored in environment variables or secrets manager"
                })
        
        return vulnerabilities
    
    def _scan_xss(self, code: str) -> list:
        patterns = [
            r'render_template\(.*\+.*\)',
            r'\.innerHTML\s*=',
            r'document\.write\(',
            r'\.html\('
        ]
        
        vulnerabilities = []
        for pattern in patterns:
            matches = re.finditer(pattern, code, re.IGNORECASE)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                vulnerabilities.append({
                    "type": "Cross-Site Scripting (XSS)",
                    "cwe": "CWE-79",
                    "severity": "high",
                    "line": line_num,
                    "code": match.group(),
                    "explanation": "User input rendered without proper sanitization"
                })
        
        return vulnerabilities
    
    def _generate_exploit(self, vulnerability: Dict[str, Any]) -> Dict[str, Any]:
        vuln_type = vulnerability["type"]
        
        if "SQL Injection" in vuln_type:
            payload = "' OR '1'='1'; DROP TABLE users; --"
            exploit = {
                "payload": payload,
                "impact": "Complete database compromise",
                "likelihood": "high",
                "proof_of_concept": f"""
# Example exploit for {vulnerability['type']}
# Inject this into user input field:
{payload}

# This will bypass authentication and drop the users table.
                """
            }
        elif "Hardcoded" in vuln_type:
            exploit = {
                "payload": "Extract secret from source code",
                "impact": "Unauthorized access to external services",
                "likelihood": "high",
                "proof_of_concept": f"""
# Secret found in code at line {vulnerability['line']}
# {vulnerability['code']}

# Use this secret to authenticate as the service
                """
            }
        else:
            exploit = {
                "payload": "N/A",
                "impact": "Unknown",
                "likelihood": "medium",
                "proof_of_concept": "Further analysis required"
            }
        
        return exploit
    
    def _calculate_risk_score(self, vulnerabilities: list) -> float:
        if not vulnerabilities:
            return 0.0
        
        severity_scores = {"critical": 10, "high": 5, "medium": 2, "low": 1}
        total_score = sum(severity_scores.get(v["severity"], 0) for v in vulnerabilities)
        
        # Normalize to 0-10 scale
        risk_score = min(total_score / len(vulnerabilities), 10.0)
        return risk_score
    
    def _generate_security_recommendations(self, vulnerabilities: list) -> list:
        recommendations = []
        
        if any(v["type"] == "SQL Injection" for v in vulnerabilities):
            recommendations.append("Use parameterized queries or ORM instead of string concatenation")
        
        if any("Hardcoded" in v["type"] for v in vulnerabilities):
            recommendations.append("Move all secrets to environment variables or a secrets manager")
        
        if any(v["type"] == "XSS" for v in vulnerabilities):
            recommendations.append("Implement input validation and output encoding for all user data")
        
        recommendations.append("Implement a Web Application Firewall (WAF)")
        recommendations.append("Regular security audits and penetration testing")
        
        return recommendations
