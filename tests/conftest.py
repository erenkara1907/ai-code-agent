"""
Pytest configuration and shared fixtures
"""
import os
import tempfile
import shutil
import pytest


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def sample_python_file(temp_dir):
    """Create a sample Python file for testing."""
    file_path = os.path.join(temp_dir, "sample.py")
    content = '''"""
Sample Python module for testing.
"""
import os
import sys
from typing import List


class SampleClass:
    """A sample class for testing."""
    
    def __init__(self, name: str):
        """Initialize with name."""
        self.name = name
    
    def get_name(self) -> str:
        """Return the name."""
        return self.name


def sample_function(items: List[str]) -> int:
    """Count items in the list."""
    return len(items)


if __name__ == "__main__":
    obj = SampleClass("test")
    print(obj.get_name())
'''
    with open(file_path, 'w') as f:
        f.write(content)
    return file_path


@pytest.fixture
def mock_api_key():
    """Mock API key for testing."""
    return "test_gemini_api_key_12345"


@pytest.fixture
def sample_project_structure(temp_dir):
    """Create a sample project structure for testing."""
    # Create directories
    src_dir = os.path.join(temp_dir, "src")
    tests_dir = os.path.join(temp_dir, "tests")
    os.makedirs(src_dir)
    os.makedirs(tests_dir)
    
    # Create pyproject.toml
    pyproject_content = '''[project]
name = "test-project"
version = "0.1.0"
dependencies = [
    "requests>=2.28.0",
    "pytest>=7.0.0",
]
'''
    with open(os.path.join(temp_dir, "pyproject.toml"), 'w') as f:
        f.write(pyproject_content)
    
    # Create main.py
    main_content = '''#!/usr/bin/env python3
"""
Main module for test project.
"""

def main():
    """Main function."""
    print("Hello from test project!")


if __name__ == "__main__":
    main()
'''
    with open(os.path.join(temp_dir, "main.py"), 'w') as f:
        f.write(main_content)
    
    # Create README.md
    readme_content = '''# Test Project

This is a test project for testing purposes.
'''
    with open(os.path.join(temp_dir, "README.md"), 'w') as f:
        f.write(readme_content)
    
    return temp_dir