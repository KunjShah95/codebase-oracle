from swarm.agents.base_agent import BaseAgent
from swarm.models import Task
from typing import Dict, Any
import re

class RefactorerAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Refactorer",
            role="Generates code changes and improvements",
            tools=["ast_transformer", "code_generator", "patch_applier"],
            expertise=["refactoring", "code_style", "modern_python"]
        )
    
    def execute(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        # Get issues from context (from other agents)
        issues = context.get("issues", [])
        
        # Generate fixes for each issue
        fixes = []
        for issue in issues:
            fix = self._generate_fix(issue, context)
            if fix:
                fixes.append(fix)
        
        # Generate additional improvements
        improvements = self._suggest_improvements(context)
        
        # Create patch
        patch = self._create_patch(fixes)
        
        return {
            "fixes": fixes,
            "improvements": improvements,
            "patch": patch,
            "apply_command": "git apply fixes.patch",
            "rollback_command": "git checkout -- ."
        }
    
    def _generate_fix(self, issue: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        issue_type = issue.get("type", "")
        
        if "SQL Injection" in issue_type:
            return self._fix_sql_injection(issue)
        
        elif "Hardcoded" in issue_type:
            return self._fix_hardcoded_secret(issue)
        
        elif "N+1 Query" in issue_type:
            return self._fix_n1_query(issue)
        
        elif "Blocking Call" in issue_type:
            return self._fix_blocking_call(issue)
        
        elif "Test Gap" in issue_type:
            return self._fix_test_gap(issue)
        
        return None
    
    def _fix_sql_injection(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        vulnerable_code = issue["code"]
        
        # Generate parameterized query
        fixed_code = vulnerable_code.replace(
            f'execute("{vulnerable_code}")',
            "execute(\"SELECT * FROM users WHERE id = ?\", (user_id,))"
        )
        
        return {
            "issue": issue["type"],
            "file": issue.get("file", "unknown"),
            "line": issue["line"],
            "vulnerable_code": vulnerable_code,
            "fixed_code": fixed_code,
            "explanation": "Use parameterized queries to prevent SQL injection"
        }
    
    def _fix_hardcoded_secret(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        vulnerable_code = issue["code"]
        
        # Extract secret name
        secret_match = re.search(r'(\w+)\s*=\s*["\'][^"\']+["\']', vulnerable_code)
        if secret_match:
            secret_name = secret_match.group(1)
            fixed_code = f'{secret_name} = os.environ.get("{secret_name.upper()}")'
        else:
            fixed_code = '# TODO: Move secret to environment variable'
        
        return {
            "issue": issue["type"],
            "file": issue.get("file", "unknown"),
            "line": issue["line"],
            "vulnerable_code": vulnerable_code,
            "fixed_code": fixed_code,
            "explanation": "Load secrets from environment variables"
        }
    
    def _fix_n1_query(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        vulnerable_code = issue["code"]
        
        # Generate optimized query
        fixed_code = """# Optimized: Prefetch related data
users = User.objects.prefetch_related('orders').all()
for user in users:
    # Access orders without additional queries
    orders = user.orders.all()
"""
        
        return {
            "issue": issue["type"],
            "file": issue.get("file", "unknown"),
            "line": issue["line"],
            "vulnerable_code": vulnerable_code,
            "fixed_code": fixed_code,
            "explanation": "Use prefetch_related() to fetch all data in one query"
        }
    
    def _fix_blocking_call(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        vulnerable_code = issue["code"]
        
        # Generate async equivalent
        if "requests.get" in vulnerable_code:
            fixed_code = """# Async equivalent
import aiohttp

async with aiohttp.ClientSession() as session:
    async with session.get(url) as response:
        data = await response.json()
"""
        elif "time.sleep" in vulnerable_code:
            fixed_code = """# Async sleep
import asyncio

await asyncio.sleep(1)
"""
        else:
            fixed_code = "# TODO: Replace with async equivalent"
        
        return {
            "issue": issue["type"],
            "file": issue.get("file", "unknown"),
            "line": issue["line"],
            "vulnerable_code": vulnerable_code,
            "fixed_code": fixed_code,
            "explanation": "Use async equivalents to avoid blocking the event loop"
        }
    
    def _fix_test_gap(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        gap_type = issue.get("gap_type", "")
        
        if gap_type == "Error Handling":
            test_code = self._generate_exception_test(issue)
        elif gap_type == "Branch Coverage":
            test_code = self._generate_branch_tests(issue)
        else:
            test_code = "# TODO: Add test for this gap"
        
        return {
            "issue": "Test Gap",
            "file": issue.get("file", "unknown"),
            "line": issue.get("line", 0),
            "gap_type": gap_type,
            "test_code": test_code,
            "explanation": f"Add test to cover {gap_type}"
        }
    
    def _suggest_improvements(self, context: Dict[str, Any]) -> list:
        suggestions = []
        
        # Check for code style issues
        if "code" in context:
            code = context["code"]
            
            if len(code.split('\n')) > 100:
                suggestions.append({
                    "type": "Function Too Long",
                    "severity": "medium",
                    "recommendation": "Split function into smaller, focused functions",
                    "example": self._split_function_example()
                })
            
            if "class " in code and "def __init__" in code:
                if len(re.findall(r'self\.\w+', code)) > 10:
                    suggestions.append({
                        "type": "Too Many Instance Variables",
                        "severity": "medium",
                        "recommendation": "Consider using composition or data classes",
                        "example": self._refactor_to_dataclass_example()
                    })
        
        # Suggest modern Python features
        suggestions.append({
            "type": "Modern Python",
            "severity": "low",
            "recommendation": "Use type hints for better code documentation",
            "example": self._add_type_hints_example()
        })
        
        return suggestions
    
    def _split_function_example(self) -> str:
        return """# Before
def process_order(order):
    # 50 lines of validation
    # 50 lines of processing
    # 50 lines of notification
    pass

# After
def validate_order(order):
    # 50 lines of validation
    pass

def process_payment(order):
    # 50 lines of processing
    pass

def send_notification(order):
    # 50 lines of notification
    pass

def process_order(order):
    validate_order(order)
    process_payment(order)
    send_notification(order)
"""
    
    def _refactor_to_dataclass_example(self) -> str:
        return """# Before
class Order:
    def __init__(self, id, customer, items, total, tax, shipping, discount, status, created_at, updated_at):
        self.id = id
        self.customer = customer
        # ... 10 more assignments

# After
from dataclasses import dataclass
from typing import List

@dataclass
class Order:
    id: int
    customer: str
    items: List[str]
    total: float
    tax: float
    shipping: float
    discount: float
    status: str
    created_at: str
    updated_at: str
"""
    
    def _add_type_hints_example(self) -> str:
        return """# Before
def process_order(order, items):
    return order.total + sum(item.price for item in items)

# After
from typing import List

def process_order(order: Order, items: List[Item]) -> float:
    return order.total + sum(item.price for item in items)
"""
    
    def _create_patch(self, fixes: list) -> str:
        patch = "--- a/original\n+++ b/fixed\n"
        
        for fix in fixes:
            patch += f"""
# Fix for: {fix['issue']}
# File: {fix['file']}
# Line: {fix['line']}

- {fix.get('vulnerable_code', '# TODO')}
+ {fix.get('fixed_code', '# TODO')}

"""
        
        return patch
