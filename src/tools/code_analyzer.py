"""
Code Analyzer Tool for AI Code Agent
"""
import os
import ast
import re
from google.genai import types


class CodeAnalyzer:
    """
    Handles code analysis tasks for the AI agent.
    """
    
    def __init__(self, working_directory: str):
        """
        Initialize code analyzer with a working directory.
        
        Args:
            working_directory: Base directory for code analysis
        """
        self.working_directory = os.path.abspath(working_directory)
    
    def analyze_python_file(self, file_path: str) -> str:
        """
        Analyze a Python file and extract structure information.
        
        Args:
            file_path: Path to the Python file (relative to working directory)
            
        Returns:
            Analysis result as formatted string
        """
        try:
            abs_path = os.path.abspath(os.path.join(self.working_directory, file_path))
            
            if not abs_path.startswith(self.working_directory):
                return f'Error: "{file_path}" is outside the working directory'
            
            if not os.path.exists(abs_path):
                return f'Error: File "{file_path}" does not exist'
            
            if not file_path.endswith('.py'):
                return f'Error: "{file_path}" is not a Python file'
            
            with open(abs_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse the AST
            try:
                tree = ast.parse(content)
            except SyntaxError as e:
                return f'Error: Syntax error in "{file_path}" at line {e.lineno}: {e.msg}'
            
            analysis = f"Analysis of {file_path}:\n"
            analysis += "=" * (len(file_path) + 12) + "\n\n"
            
            # Count different node types
            imports = []
            functions = []
            classes = []
            global_vars = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    for alias in node.names:
                        imports.append(f"{module}.{alias.name}" if module else alias.name)
                elif isinstance(node, ast.FunctionDef):
                    if node.col_offset == 0:  # Top-level function
                        args = [arg.arg for arg in node.args.args]
                        functions.append(f"{node.name}({', '.join(args)})")
                elif isinstance(node, ast.ClassDef):
                    if node.col_offset == 0:  # Top-level class
                        methods = []
                        for item in node.body:
                            if isinstance(item, ast.FunctionDef):
                                methods.append(item.name)
                        classes.append(f"{node.name} (methods: {', '.join(methods) if methods else 'none'})")
                elif isinstance(node, ast.Assign):
                    if node.col_offset == 0:  # Top-level assignment
                        for target in node.targets:
                            if isinstance(target, ast.Name):
                                global_vars.append(target.id)
            
            # Build analysis result
            if imports:
                analysis += "Imports:\n"
                for imp in set(imports):
                    analysis += f"  - {imp}\n"
                analysis += "\n"
            
            if classes:
                analysis += "Classes:\n"
                for cls in classes:
                    analysis += f"  - {cls}\n"
                analysis += "\n"
            
            if functions:
                analysis += "Functions:\n"
                for func in functions:
                    analysis += f"  - {func}\n"
                analysis += "\n"
            
            if global_vars:
                analysis += "Global Variables:\n"
                for var in global_vars:
                    analysis += f"  - {var}\n"
                analysis += "\n"
            
            # Code metrics
            lines = content.split('\n')
            total_lines = len(lines)
            code_lines = len([line for line in lines if line.strip() and not line.strip().startswith('#')])
            comment_lines = len([line for line in lines if line.strip().startswith('#')])
            
            analysis += "Code Metrics:\n"
            analysis += f"  - Total lines: {total_lines}\n"
            analysis += f"  - Code lines: {code_lines}\n"
            analysis += f"  - Comment lines: {comment_lines}\n"
            analysis += f"  - Classes: {len(classes)}\n"
            analysis += f"  - Functions: {len(functions)}\n"
            analysis += f"  - Imports: {len(set(imports))}\n"
            
            return analysis.strip()
            
        except Exception as e:
            return f"Error analyzing file: {str(e)}"
    
    def detect_code_issues(self, file_path: str) -> str:
        """
        Detect potential code issues and improvements.
        
        Args:
            file_path: Path to the file to analyze
            
        Returns:
            Issues and suggestions as formatted string
        """
        try:
            abs_path = os.path.join(self.working_directory, file_path)
            
            if not os.path.exists(abs_path):
                return f'Error: File "{file_path}" does not exist'
            
            with open(abs_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            issues = []
            suggestions = []
            
            lines = content.split('\n')
            
            # Check for common issues
            for i, line in enumerate(lines, 1):
                # Long lines
                if len(line) > 88:
                    issues.append(f"Line {i}: Line too long ({len(line)} chars)")
                
                # TODO comments
                if 'TODO' in line or 'FIXME' in line:
                    issues.append(f"Line {i}: Contains TODO/FIXME comment")
                
                # Print statements (should be logging)
                if re.search(r'\bprint\s*\(', line) and not line.strip().startswith('#'):
                    suggestions.append(f"Line {i}: Consider using logging instead of print()")
                
                # Bare except
                if re.search(r'except\s*:', line):
                    issues.append(f"Line {i}: Bare except clause - specify exception type")
            
            # Check for missing docstrings (Python files)
            if file_path.endswith('.py'):
                try:
                    tree = ast.parse(content)
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                            if node.col_offset == 0:  # Top-level
                                docstring = ast.get_docstring(node)
                                if not docstring:
                                    suggestions.append(f"{node.__class__.__name__} '{node.name}': Missing docstring")
                except SyntaxError:
                    pass  # Already handled in analyze_python_file
            
            result = f"Code Review for {file_path}:\n"
            result += "=" * (len(file_path) + 16) + "\n\n"
            
            if issues:
                result += "🚨 Issues Found:\n"
                for issue in issues:
                    result += f"  - {issue}\n"
                result += "\n"
            
            if suggestions:
                result += "💡 Suggestions:\n"
                for suggestion in suggestions:
                    result += f"  - {suggestion}\n"
                result += "\n"
            
            if not issues and not suggestions:
                result += "✅ No issues found! Code looks good.\n"
            
            return result.strip()
            
        except Exception as e:
            return f"Error reviewing code: {str(e)}"
    
    def get_project_dependencies(self) -> str:
        """
        Analyze project dependencies from various configuration files.
        
        Returns:
            Dependencies analysis as formatted string
        """
        try:
            result = "Project Dependencies Analysis:\n"
            result += "================================\n\n"
            
            dependencies = {}
            
            # Check pyproject.toml
            pyproject_path = os.path.join(self.working_directory, "pyproject.toml")
            if os.path.exists(pyproject_path):
                with open(pyproject_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Simple regex parsing for dependencies
                    deps = re.findall(r'"([^"]+[><=!]*[^"]*)"', content)
                    if deps:
                        dependencies['pyproject.toml'] = deps
            
            # Check requirements.txt
            req_path = os.path.join(self.working_directory, "requirements.txt")
            if os.path.exists(req_path):
                with open(req_path, 'r', encoding='utf-8') as f:
                    deps = [line.strip() for line in f.readlines() 
                           if line.strip() and not line.startswith('#')]
                    if deps:
                        dependencies['requirements.txt'] = deps
            
            # Check package.json
            package_path = os.path.join(self.working_directory, "package.json")
            if os.path.exists(package_path):
                result += "📦 Node.js project detected (package.json found)\n"
            
            # Display results
            if dependencies:
                for source, deps in dependencies.items():
                    result += f"📋 From {source}:\n"
                    for dep in deps:
                        result += f"  - {dep}\n"
                    result += "\n"
            else:
                result += "ℹ️  No dependency files found (pyproject.toml, requirements.txt)\n"
            
            return result.strip()
            
        except Exception as e:
            return f"Error analyzing dependencies: {str(e)}"
    
    def execute(self, function_name: str, **kwargs) -> str:
        """
        Execute a code analysis function.
        
        Args:
            function_name: Name of the function to execute
            **kwargs: Function arguments
            
        Returns:
            Function result
        """
        if function_name == "analyze_python_file":
            return self.analyze_python_file(kwargs.get("file_path", ""))
        elif function_name == "detect_code_issues":
            return self.detect_code_issues(kwargs.get("file_path", ""))
        elif function_name == "get_project_dependencies":
            return self.get_project_dependencies()
        else:
            return f"Unknown function: {function_name}"
    
    def get_schema_analyze_python_file(self) -> types.FunctionDeclaration:
        """Get function schema for analyze_python_file."""
        return types.FunctionDeclaration(
            name="analyze_python_file",
            description="Analyzes a Python file structure including classes, functions, imports, and code metrics.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "file_path": types.Schema(
                        type=types.Type.STRING,
                        description="Path to the Python file to analyze (relative to working directory).",
                    ),
                },
                required=["file_path"],
            ),
        )
    
    def get_schema_detect_code_issues(self) -> types.FunctionDeclaration:
        """Get function schema for detect_code_issues."""
        return types.FunctionDeclaration(
            name="detect_code_issues",
            description="Detects potential code issues, improvements, and provides suggestions for better code quality.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "file_path": types.Schema(
                        type=types.Type.STRING,
                        description="Path to the file to review (relative to working directory).",
                    ),
                },
                required=["file_path"],
            ),
        )
    
    def get_schema_get_project_dependencies(self) -> types.FunctionDeclaration:
        """Get function schema for get_project_dependencies."""
        return types.FunctionDeclaration(
            name="get_project_dependencies",
            description="Analyzes project dependencies from configuration files like pyproject.toml, requirements.txt, package.json.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={},
            ),
        )