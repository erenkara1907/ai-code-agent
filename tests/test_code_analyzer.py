"""
Tests for code analyzer tool
"""
import os
import tempfile
import shutil

from src.tools.code_analyzer import CodeAnalyzer


class TestCodeAnalyzer:
    """Test class for CodeAnalyzer tool."""
    
    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.temp_dir = tempfile.mkdtemp()
        self.analyzer = CodeAnalyzer(self.temp_dir)
        
        # Create test Python files
        self.good_file = os.path.join(self.temp_dir, "good_code.py")
        with open(self.good_file, 'w') as f:
            f.write('''"""
A well-written Python module for testing.
"""
import os
import sys
from typing import List


class TestClass:
    """A test class with proper structure."""
    
    def __init__(self, name: str):
        """Initialize with name."""
        self.name = name
    
    def get_name(self) -> str:
        """Return the name."""
        return self.name


def test_function(items: List[str]) -> int:
    """Count items in the list."""
    return len(items)


if __name__ == "__main__":
    test_obj = TestClass("test")
    print(test_obj.get_name())
''')
        
        self.problematic_file = os.path.join(self.temp_dir, "problematic_code.py")
        with open(self.problematic_file, 'w') as f:
            f.write('''# File with various issues
import os, sys, json  # Multiple imports on one line
from typing import *  # Wildcard import

def long_function_name_that_exceeds_recommended_length_and_should_be_flagged():
    print("This is a very long line that definitely exceeds the 88 character limit and should be flagged by the analyzer")
    # TODO: Fix this function
    try:
        result = some_operation()
    except:  # Bare except
        print("Error occurred")
    return result

class TestClass:
    def method_without_docstring(self):
        pass
''')
        
        self.syntax_error_file = os.path.join(self.temp_dir, "syntax_error.py")
        with open(self.syntax_error_file, 'w') as f:
            f.write('''# File with syntax error
def broken_function(
    print("Missing closing parenthesis")
''')
        
        # Create pyproject.toml for dependency testing
        self.pyproject_file = os.path.join(self.temp_dir, "pyproject.toml")
        with open(self.pyproject_file, 'w') as f:
            f.write('''[project]
name = "test-project"
dependencies = [
    "requests>=2.28.0",
    "flask==2.3.2",
]
''')
    
    def teardown_method(self):
        """Clean up after each test method."""
        shutil.rmtree(self.temp_dir)
    
    def test_analyze_python_file_good_code(self):
        """Test analyzing well-structured Python file."""
        result = self.analyzer.analyze_python_file("good_code.py")
        
        assert "Analysis of good_code.py" in result
        assert "Imports:" in result
        assert "Classes:" in result
        assert "TestClass" in result
        assert "Functions:" in result
        assert "test_function" in result
        assert "Code Metrics:" in result
        assert "Total lines:" in result
    
    def test_analyze_python_file_nonexistent(self):
        """Test analyzing non-existent file."""
        result = self.analyzer.analyze_python_file("nonexistent.py")
        assert "Error: File" in result
        assert "does not exist" in result
    
    def test_analyze_python_file_non_python(self):
        """Test analyzing non-Python file."""
        # Create a text file
        text_file = os.path.join(self.temp_dir, "test.txt")
        with open(text_file, 'w') as f:
            f.write("This is not a Python file")
        
        result = self.analyzer.analyze_python_file("test.txt")
        assert "Error:" in result
        assert "is not a Python file" in result
    
    def test_analyze_python_file_syntax_error(self):
        """Test analyzing Python file with syntax error."""
        result = self.analyzer.analyze_python_file("syntax_error.py")
        assert "Error: Syntax error" in result
    
    def test_analyze_python_file_outside_working_dir(self):
        """Test analyzing file outside working directory."""
        result = self.analyzer.analyze_python_file("../outside.py")
        assert "Error:" in result
        assert "outside the working directory" in result
    
    def test_detect_code_issues_problematic_code(self):
        """Test detecting issues in problematic code."""
        result = self.analyzer.detect_code_issues("problematic_code.py")
        
        assert "Code Review for problematic_code.py" in result
        assert "Issues Found:" in result
        assert "Line too long" in result
        assert "Bare except clause" in result
        assert "Suggestions:" in result
        assert "Missing docstring" in result
    
    def test_detect_code_issues_good_code(self):
        """Test detecting issues in well-written code."""
        result = self.analyzer.detect_code_issues("good_code.py")
        
        # Should have minimal issues
        assert "Code Review for good_code.py" in result
        # May have some suggestions but should be mostly clean
    
    def test_detect_code_issues_nonexistent_file(self):
        """Test detecting issues in non-existent file."""
        result = self.analyzer.detect_code_issues("nonexistent.py")
        assert "Error: File" in result
        assert "does not exist" in result
    
    def test_get_project_dependencies_with_pyproject(self):
        """Test getting project dependencies from pyproject.toml."""
        result = self.analyzer.get_project_dependencies()
        
        assert "Project Dependencies Analysis:" in result
        assert "From pyproject.toml:" in result
        assert "requests" in result
        assert "flask" in result
    
    def test_get_project_dependencies_no_files(self):
        """Test getting dependencies when no config files exist."""
        # Remove the pyproject.toml file
        os.remove(self.pyproject_file)
        
        result = self.analyzer.get_project_dependencies()
        assert "Project Dependencies Analysis:" in result
        assert "No dependency files found" in result
    
    def test_execute_valid_function(self):
        """Test executing valid function through execute method."""
        result = self.analyzer.execute("analyze_python_file", file_path="good_code.py")
        assert "Analysis of good_code.py" in result
    
    def test_execute_invalid_function(self):
        """Test executing invalid function through execute method."""
        result = self.analyzer.execute("invalid_function")
        assert "Unknown function" in result
    
    def test_code_metrics_calculation(self):
        """Test that code metrics are calculated correctly."""
        result = self.analyzer.analyze_python_file("good_code.py")
        
        # Should contain various metrics
        assert "Total lines:" in result
        assert "Code lines:" in result
        assert "Comment lines:" in result
        assert "Classes:" in result
        assert "Functions:" in result
        assert "Imports:" in result
    
    def test_import_analysis(self):
        """Test that imports are correctly analyzed."""
        result = self.analyzer.analyze_python_file("good_code.py")
        
        assert "Imports:" in result
        assert "os" in result
        assert "sys" in result
        assert "typing.List" in result or "List" in result
    
    def test_class_and_method_detection(self):
        """Test that classes and methods are correctly detected."""
        result = self.analyzer.analyze_python_file("good_code.py")
        
        assert "Classes:" in result
        assert "TestClass" in result
        assert "methods:" in result
        assert "__init__" in result or "get_name" in result
    
    def test_function_detection(self):
        """Test that functions are correctly detected."""
        result = self.analyzer.analyze_python_file("good_code.py")
        
        assert "Functions:" in result
        assert "test_function" in result