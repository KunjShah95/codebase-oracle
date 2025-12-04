from swarm.agents.base_agent import BaseAgent
from swarm.models import Task
from typing import Dict, Any
import re
import os 

class TesterAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Tester",
            role="Generates tests and finds coverage gaps",
            tools=["coverage_analyzer", "test_generator", "mutation_tester"],
            expertise=["tdd", "pytest", "test_doubles"]
        )
    
    def execute(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        target = task.target
        
        # Get code
        if "code" in context:
            code = context["code"]
        else:
            parser = self.get_tool("code_parser")
            code = parser.parse_file(target)
        
        # Analyze test coverage
        coverage = self._analyze_coverage(code, target)
        
        # Find test gaps
        test_gaps = self._identify_test_gaps(code, coverage)
        
        # Generate missing tests
        generated_tests = self._generate_tests_for_gaps(test_gaps, code)
        
        # Analyze existing tests
        existing_tests = self._analyze_existing_tests(target)
        
        return {
            "coverage": coverage,
            "test_gaps": test_gaps,
            "generated_tests": generated_tests,
            "existing_tests_analysis": existing_tests,
            "recommendations": self._generate_testing_recommendations(coverage, test_gaps)
        }
    
    def _analyze_coverage(self, code: str, target: str) -> Dict[str, Any]:
        # Simple coverage analysis
        lines = code.split('\n')
        total_lines = len(lines)
        
        # Count lines that should be tested
        testable_lines = 0
        for line in lines:
            stripped = line.strip()
            if (stripped and not stripped.startswith('#') and 
                not stripped.startswith('import') and 
                not stripped.startswith('from')):
                testable_lines += 1
        
        # Check if test file exists
        test_file = target.replace('.py', '_test.py').replace('.py', '_tests.py')
        test_lines = 0
        if os.path.exists(test_file):
            try:
                with open(test_file, 'r', encoding='utf-8') as f:
                    test_lines = len(f.readlines())
            except (PermissionError, OSError):
                pass
        
        coverage_percentage = (test_lines / testable_lines * 100) if testable_lines > 0 else 0
        
        return {
            "total_lines": total_lines,
            "testable_lines": testable_lines,
            "test_lines": test_lines,
            "coverage_percentage": round(coverage_percentage, 2),
            "uncovered_lines": self._find_uncovered_lines(code, test_file)
        }
    
    def _find_uncovered_lines(self, code: str, test_file: str) -> list:
        if not os.path.exists(test_file):
            return [{"line": i+1, "code": line} for i, line in enumerate(code.split('\n')) if line.strip()]
        
        try:
            with open(test_file, 'r', encoding='utf-8') as f:
                test_code = f.read()
        except (PermissionError, OSError):
            return [{"line": i+1, "code": line} for i, line in enumerate(code.split('\n')) if line.strip()]
        
        uncovered = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped or stripped.startswith('#'):
                continue
            
            # Check if this line is tested
            func_match = re.search(r'def (\w+)', line)
            if func_match:
                func_name = func_match.group(1)
                if func_name not in test_code:
                    uncovered.append({
                        "line": i+1,
                        "code": line,
                        "reason": f"Function '{func_name}' not called in tests"
                    })
        
        return uncovered
    
    def _identify_test_gaps(self, code: str, coverage: Dict[str, Any]) -> list:
        gaps = []
        
        # Check for error handling
        if "try:" in code and "except" in code:
            # Check if exceptions are tested
            if "raise" not in coverage.get("test_code", ""):
                gaps.append({
                    "type": "Error Handling",
                    "severity": "high",
                    "description": "Exception handling not tested",
                    "recommendation": "Add tests for all exception paths"
                })
        
        # Check for edge cases
        if "if " in code:
            # Check if all branches are tested
            gaps.append({
                "type": "Branch Coverage",
                "severity": "medium",
                "description": "Not all conditional branches may be tested",
                "recommendation": "Use coverage.py to verify branch coverage"
            })
        
        # Check for integration points
        if "requests." in code or "http" in code:
            gaps.append({
                "type": "Integration Testing",
                "severity": "high",
                "description": "External API calls not mocked in tests",
                "recommendation": "Use pytest-mock or responses library"
            })
        
        # Check for async functions
        if "async def" in code:
            gaps.append({
                "type": "Async Testing",
                "severity": "medium",
                "description": "Async functions require special testing",
                "recommendation": "Use pytest-asyncio and async mocks"
            })
        
        return gaps
    
    def _generate_tests_for_gaps(self, gaps: list, code: str) -> list:
        generated_tests = []
        
        for gap in gaps:
            gap_type = gap["type"]
            
            if gap_type == "Error Handling":
                generated_tests.append({
                    "test_type": "Exception Test",
                    "code": self._generate_exception_test(code),
                    "priority": "high"
                })
            
            elif gap_type == "Branch Coverage":
                generated_tests.append({
                    "test_type": "Branch Test",
                    "code": self._generate_branch_tests(code),
                    "priority": "medium"
                })
            
            elif gap_type == "Integration Testing":
                generated_tests.append({
                    "test_type": "Integration Test",
                    "code": self._generate_integration_test(code),
                    "priority": "high"
                })
            
            elif gap_type == "Async Testing":
                generated_tests.append({
                    "test_type": "Async Test",
                    "code": self._generate_async_test(code),
                    "priority": "medium"
                })
        
        return generated_tests
    
    def _generate_exception_test(self, code: str) -> str:
        func_name = re.search(r'def (\w+)', code).group(1)
        return f"""def test_{func_name}_raises_exception():
    # Arrange
    invalid_input = None
    
    # Act & Assert
    with pytest.raises(ValueError):
        {func_name}(invalid_input)
"""
    
    def _generate_branch_tests(self, code: str) -> str:
        func_name = re.search(r'def (\w+)', code).group(1)
        return f"""def test_{func_name}_all_branches():
    # Test branch 1
    result1 = {func_name}(valid_input=True)
    assert result1 == expected_result_1
    
    # Test branch 2
    result2 = {func_name}(valid_input=False)
    assert result2 == expected_result_2
    
    # Test edge case
    result3 = {func_name}(valid_input=None)
    assert result3 == expected_result_3
"""
    
    def _generate_integration_test(self, code: str) -> str:
        func_name = re.search(r'def (\w+)', code).group(1)
        return f"""@responses.activate
def test_{func_name}_api_integration():
    # Mock external API
    responses.add(
        responses.GET,
        'https://api.example.com/endpoint',
        json={{'key': 'value'}},
        status=200
    )
    
    # Call function
    result = {func_name}()
    
    # Assert
    assert result == expected_result
    assert len(responses.calls) == 1
"""
    
    def _generate_async_test(self, code: str) -> str:
        func_name = re.search(r'async def (\w+)', code).group(1)
        return f"""@pytest.mark.asyncio
async def test_{func_name}_async():
    # Arrange
    mock_data = AsyncMock(return_value='test')
    
    # Act
    result = await {func_name}(mock_data)
    
    # Assert
    assert result == expected_result
    mock_data.assert_called_once()
"""
    
    def _analyze_existing_tests(self, target: str) -> Dict[str, Any]:
        test_file = target.replace('.py', '_test.py').replace('.py', '_tests.py')
        
        if not os.path.exists(test_file):
            return {
                "exists": False,
                "test_count": 0,
                "quality_score": 0,
                "issues": ["No test file found"]
            }
        
        try:
            with open(test_file, 'r', encoding='utf-8') as f:
                test_code = f.read()
        except (PermissionError, OSError):
            return {
                "exists": False,
                "test_count": 0,
                "quality_score": 0,
                "issues": ["Cannot read test file"]
            }
        
        test_count = len(re.findall(r'def test_', test_code))
        
        # Analyze test quality
        issues = []
        if "mock" not in test_code and "patch" not in test_code:
            issues.append("No mocking detected - tests may be slow and brittle")
        
        if "pytest" not in test_code:
            issues.append("Not using pytest features - consider parameterized tests")
        
        if "given" not in test_code.lower() and "when" not in test_code.lower():
            issues.append("Tests not following Given-When-Then pattern")
        
        quality_score = max(0, 100 - len(issues) * 20)
        
        return {
            "exists": True,
            "test_count": test_count,
            "quality_score": quality_score,
            "issues": issues,
            "suggestions": self._improve_test_quality(test_code, issues)
        }
    
    def _improve_test_quality(self, test_code: str, issues: list) -> list:
        suggestions = []
        
        if "No mocking detected" in issues:
            suggestions.append("Use pytest-mock for fast, isolated tests")
        
        if "Not using pytest features" in issues:
            suggestions.append("Use @pytest.mark.parametrize for data-driven tests")
        
        if "Given-When-Then pattern" in issues:
            suggestions.append("Structure tests with Given-When-Then comments for clarity")
        
        return suggestions
    
    def _generate_testing_recommendations(self, coverage: Dict[str, Any], gaps: list) -> list:
        recommendations = []
        
        if coverage["coverage_percentage"] < 80:
            recommendations.append(f"Increase coverage from {coverage['coverage_percentage']}% to 80%+")
        
        if gaps:
            recommendations.append(f"Address {len(gaps)} test gaps identified")
        
        recommendations.append("Run mutation testing with mutmut")
        recommendations.append("Add property-based tests with hypothesis")
        recommendations.append("Implement contract testing for external APIs")
        
        return recommendations
