import re
from typing import Dict, List, Any

class SecurityScanner:
    def __init__(self):
        self.vulnerability_patterns = {
            "sql_injection": [
                r'f".*SELECT.*\{.*\}',
                r'\.format\(.*SELECT',
                r'%.*SELECT.*%',
                r'execute\(".*%s'
            ],
            "xss": [
                r'render_template\(.*\+.*\)',
                r'\.innerHTML\s*=',
                r'document\.write\(',
                r'\.html\('
            ],
            "hardcoded_secrets": {
                "api_key": r'api_key\s*=\s*["\'][^"\']{10,}["\']',
                "password": r'password\s*=\s*["\'][^"\']{6,}["\']',
                "secret": r'secret\s*=\s*["\'][^"\']{10,}["\']',
                "token": r'token\s*=\s*["\'][^"\']{10,}["\']'
            }
        }
    
    def scan(self, code: str, filepath: str = "") -> List[Dict[str, Any]]:
        vulnerabilities = []
        
        for vuln_type, patterns in self.vulnerability_patterns.items():
            if vuln_type == "hardcoded_secrets":
                for secret_type, pattern in patterns.items():
                    matches = re.finditer(pattern, code, re.IGNORECASE)
                    for match in matches:
                        line_num = code[:match.start()].count('\n') + 1
                        vulnerabilities.append({
                            "type": f"Hardcoded {secret_type}",
                            "cwe": "CWE-798",
                            "severity": "high",
                            "line": line_num,
                            "file": filepath,
                            "code": match.group(),
                            "explanation": f"{secret_type} should be stored in environment variables"
                        })
            else:
                for pattern in patterns:
                    matches = re.finditer(pattern, code, re.IGNORECASE)
                    for match in matches:
                        line_num = code[:match.start()].count('\n') + 1
                        vulnerabilities.append({
                            "type": self._get_vulnerability_name(vuln_type),
                            "cwe": self._get_cwe(vuln_type),
                            "severity": self._get_severity(vuln_type),
                            "line": line_num,
                            "file": filepath,
                            "code": match.group(),
                            "explanation": self._get_explanation(vuln_type)
                        })
        
        return vulnerabilities
    
    def _get_vulnerability_name(self, vuln_type: str) -> str:
        names = {
            "sql_injection": "SQL Injection",
            "xss": "Cross-Site Scripting (XSS)"
        }
        return names.get(vuln_type, "Unknown Vulnerability")
    
    def _get_cwe(self, vuln_type: str) -> str:
        cwe_ids = {
            "sql_injection": "CWE-89",
            "xss": "CWE-79"
        }
        return cwe_ids.get(vuln_type, "CWE-Unknown")
    
    def _get_severity(self, vuln_type: str) -> str:
        severities = {
            "sql_injection": "critical",
            "xss": "high"
        }
        return severities.get(vuln_type, "medium")
    
    def _get_explanation(self, vuln_type: str) -> str:
        explanations = {
            "sql_injection": "User input directly concatenated into SQL query",
            "xss": "User input rendered without proper sanitization"
        }
        return explanations.get(vuln_type, "Potential security vulnerability")
    
    def generate_exploit(self, vulnerability: Dict[str, Any]) -> Dict[str, Any]:
        vuln_type = vulnerability["type"]
        
        if "SQL Injection" in vuln_type:
            payload = "' OR '1'='1'; DROP TABLE users; --"
            return {
                "payload": payload,
                "impact": "Complete database compromise",
                "likelihood": "high",
                "proof_of_concept": f"""
# Example exploit for {vuln_type}
# Inject this into user input field:
{payload}

# This will bypass authentication and drop the users table.
                """
            }
        elif "Hardcoded" in vuln_type:
            return {
                "payload": "Extract secret from source code",
                "impact": "Unauthorized access to external services",
                "likelihood": "high",
                "proof_of_concept": f"""
# Secret found in code at line {vulnerability['line']}
# {vulnerability['code']}

# Use this secret to authenticate as the service
                """
            }
        
        return {
            "payload": "N/A",
            "impact": "Unknown",
            "likelihood": "medium",
            "proof_of_concept": "Further analysis required"
        }
