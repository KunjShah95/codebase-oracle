import re
from typing import Dict, List, Any

class TestGenerator:
    __test__ = False
    def __init__(self):
        self.test_templates = {
            "exception": """
def test_{func_name}_raises_{exception}():
    # Arrange
    invalid_input = None
    
    # Act & Assert
    with pytest.raises({exception}):
        {func_name}(invalid_input)
""",
            "branch": """
def test_{func_name}_all_branches():
    # Test branch 1
    result1 = {func_name}(valid_input=True)
    assert result1 == expected_result_1
    
    # Test branch 2
    result2 = {func_name}(valid_input=False)
    assert result2 == expected_result_2
""",
            "integration": """
@responses.activate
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
""",
            "async": """
@pytest.mark.asyncio
async def test_{func_name}_async():
    # Arrange
    mock_data = AsyncMock(return_value='test')
    
    # Act
    result = await {func_name}(mock_data)
    
    # Assert
    assert result == expected_result
    mock_data.assert_called_once()
"""
        }
    
    def generate_test(self, gap_type: str, function_name: str) -> str:
        template = self.test_templates.get(gap_type, "")
        if not template:
            return f"# TODO: Add test for {function_name}"
        
        if gap_type == "exception":
            return template.format(func_name=function_name, exception="ValueError")
        else:
            return template.format(func_name=function_name)
    
    def analyze_coverage(self, code: str, test_code: str) -> Dict[str, Any]:
        lines = code.split('\n')
        testable_lines = 0
        
        for line in lines:
            stripped = line.strip()
            if (stripped and not stripped.startswith('#') and 
                not stripped.startswith('import') and 
                not stripped.startswith('from')):
                testable_lines += 1
        
        test_lines = len(test_code.split('\n')) if test_code else 0
        coverage_percentage = (test_lines / testable_lines * 100) if testable_lines > 0 else 0
        
        return {
            "total_lines": len(lines),
            "testable_lines": testable_lines,
            "test_lines": test_lines,
            "coverage_percentage": round(coverage_percentage, 2)
        }
