#!/usr/bin/env python3
"""
Basic usage examples for AI Code Agent

This file demonstrates how to use the AI Code Agent programmatically
as well as through the command line interface.
"""

import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.agent import CodeAgent


def basic_cli_examples():
    """
    Examples of using the AI Code Agent through command line.
    These commands should be run from the project root directory.
    """
    print("=== Basic CLI Examples ===\n")
    
    examples = [
        # File Operations
        ('List Python files', 'python main.py "List all Python files in this project"'),
        ('Read file', 'python main.py "Read the main.py file"'),
        ('Search in files', 'python main.py "Search for import in Python files"'),
        
        # Code Analysis
        ('Analyze Python file', 'python main.py "Analyze src/agent.py structure"'),
        ('Detect code issues', 'python main.py "Review main.py for code quality issues"'),
        ('Project dependencies', 'python main.py "Analyze project dependencies"'),
        
        # Project Intelligence
        ('Detect project type', 'python main.py "What type of project is this?"'),
        ('Project improvements', 'python main.py "Suggest improvements for this project"'),
        
        # Code Generation
        ('Generate README', 'python main.py "Create a README.md file"'),
        ('Generate .gitignore', 'python main.py "Create .gitignore for Python project"'),
        ('Generate module', 'python main.py "Create utils.py module with helper functions"'),
        ('Generate tests', 'python main.py "Create test file for agent module"'),
        
        # Advanced Usage
        ('Verbose mode', 'python main.py "Analyze project structure" --verbose'),
        ('Complex analysis', 'python main.py "Complete project analysis with recommendations"'),
    ]
    
    for description, command in examples:
        print(f"# {description}")
        print(f"{command}")
        print()


def programmatic_usage_examples():
    """
    Examples of using the AI Code Agent programmatically.
    """
    print("=== Programmatic Usage Examples ===\n")
    
    try:
        # Initialize the agent
        agent = CodeAgent()
        
        print("1. Simple file listing:")
        response = agent.chat("List files in the current directory")
        print(f"Response: {response[:100]}...\n")
        
        print("2. Code analysis:")
        response = agent.chat("Analyze the structure of main.py")
        print(f"Response: {response[:100]}...\n")
        
        print("3. Project type detection:")
        response = agent.chat("What type of project is this?")
        print(f"Response: {response[:100]}...\n")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure GEMINI_API_KEY is set in your environment.")


def workflow_examples():
    """
    Examples of common workflows using the AI Code Agent.
    """
    print("=== Common Workflow Examples ===\n")
    
    workflows = {
        "New Project Setup": [
            'python main.py "Detect project type and structure"',
            'python main.py "Create appropriate .gitignore file"',
            'python main.py "Generate comprehensive README.md"',
            'python main.py "Suggest project structure improvements"',
        ],
        
        "Code Review Workflow": [
            'python main.py "Analyze all Python files for code quality"',
            'python main.py "Detect potential security issues"',
            'python main.py "Check code formatting and style issues"',
            'python main.py "Suggest refactoring opportunities"',
        ],
        
        "Documentation Workflow": [
            'python main.py "Generate README with current project structure"',
            'python main.py "Create API documentation for main modules"',
            'python main.py "Add missing docstrings to Python files"',
            'python main.py "Create usage examples"',
        ],
        
        "Testing Setup Workflow": [
            'python main.py "Create tests directory structure"',
            'python main.py "Generate test files for main modules"',
            'python main.py "Create pytest configuration"',
            'python main.py "Add test examples and fixtures"',
        ],
    }
    
    for workflow_name, commands in workflows.items():
        print(f"## {workflow_name}")
        for i, command in enumerate(commands, 1):
            print(f"{i}. {command}")
        print()


def advanced_examples():
    """
    Advanced usage examples for power users.
    """
    print("=== Advanced Usage Examples ===\n")
    
    advanced = [
        # Complex queries
        ("Multi-step analysis", 
         'python main.py "Analyze this project comprehensively: check code quality, '
         'detect issues, suggest improvements, and create missing documentation"'),
        
        ("Custom module generation",
         'python main.py "Create a database_manager.py module with DatabaseManager class, '
         'connect/disconnect methods, and CRUD operations for user management"'),
        
        ("Automated refactoring suggestions",
         'python main.py "Review all Python files, identify code smells, suggest design '
         'pattern improvements, and recommend best practices"'),
        
        ("Project migration assistance",
         'python main.py "Help migrate this project structure to follow modern Python '
         'packaging standards with src layout and proper configuration"'),
        
        ("Security audit",
         'python main.py "Perform security audit: check dependencies for vulnerabilities, '
         'identify potential security issues in code, and suggest improvements"'),
    ]
    
    for description, command in advanced:
        print(f"# {description}")
        print(f"{command}")
        print()


def integration_examples():
    """
    Examples of integrating AI Code Agent with other tools.
    """
    print("=== Integration Examples ===\n")
    
    integrations = {
        "Git Hooks": [
            "# Pre-commit hook example",
            "#!/bin/bash",
            'python main.py "Review staged files for code quality issues"',
            "# Add to .git/hooks/pre-commit",
        ],
        
        "CI/CD Pipeline": [
            "# GitHub Actions example",
            "- name: Code Quality Check",
            "  run: |",
            '    python main.py "Analyze code quality and generate report"',
            '    python main.py "Check for security issues"',
        ],
        
        "Development Scripts": [
            "# Development helper script",
            "#!/bin/bash",
            'python main.py "Generate missing documentation"',
            'python main.py "Update project dependencies analysis"',
            'python main.py "Create test files for new modules"',
        ],
    }
    
    for integration_name, script_lines in integrations.items():
        print(f"## {integration_name}")
        for line in script_lines:
            print(line)
        print()


if __name__ == "__main__":
    """
    Run all examples when script is executed directly.
    """
    print("🤖 AI Code Agent - Usage Examples\n")
    print("=" * 50)
    
    # Check if API key is available
    if not os.getenv('GEMINI_API_KEY'):
        print("⚠️  Warning: GEMINI_API_KEY not found in environment variables")
        print("Some examples may not work without proper API configuration.\n")
    
    basic_cli_examples()
    print("=" * 50)
    
    # Only run programmatic examples if API key is available
    if os.getenv('GEMINI_API_KEY'):
        programmatic_usage_examples()
        print("=" * 50)
    
    workflow_examples()
    print("=" * 50)
    
    advanced_examples()
    print("=" * 50)
    
    integration_examples()
    print("=" * 50)
    
    print("For more examples and documentation, visit: README.md")
    print("To run any of these examples, copy the command and run it in your terminal.")