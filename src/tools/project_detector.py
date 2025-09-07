"""
Project Structure Detection Tool for AI Code Agent
"""
import os
import json
from google.genai import types


class ProjectDetector:
    """
    Detects and analyzes project structure and technology stack.
    """
    
    def __init__(self, working_directory: str):
        """
        Initialize project detector with a working directory.
        
        Args:
            working_directory: Base directory for project analysis
        """
        self.working_directory = os.path.abspath(working_directory)
    
    def detect_project_type(self) -> str:
        """
        Detect the type of project based on configuration files and structure.
        
        Returns:
            Project analysis as formatted string
        """
        try:
            analysis = "Project Type Analysis:\n"
            analysis += "=====================\n\n"
            
            project_indicators = {
                'Python': [],
                'Node.js': [],
                'Java': [],
                'Go': [],
                'Rust': [],
                'C/C++': [],
                'Frontend': []
            }
            
            # Check for configuration files
            config_files = {
                'pyproject.toml': 'Python',
                'requirements.txt': 'Python',
                'setup.py': 'Python',
                'Pipfile': 'Python',
                'poetry.lock': 'Python',
                'package.json': 'Node.js',
                'yarn.lock': 'Node.js',
                'package-lock.json': 'Node.js',
                'pom.xml': 'Java',
                'build.gradle': 'Java',
                'Cargo.toml': 'Rust',
                'go.mod': 'Go',
                'Makefile': 'C/C++',
                'CMakeLists.txt': 'C/C++',
                'webpack.config.js': 'Frontend',
                'vite.config.js': 'Frontend',
                'angular.json': 'Frontend',
                'next.config.js': 'Frontend'
            }
            
            for config_file, tech in config_files.items():
                if os.path.exists(os.path.join(self.working_directory, config_file)):
                    project_indicators[tech].append(f"✓ {config_file}")
            
            # Check for common directories
            directory_indicators = {
                'src': 'Source code directory',
                'lib': 'Library directory',
                'bin': 'Binary directory',
                'tests': 'Test directory',
                'test': 'Test directory',
                'docs': 'Documentation directory',
                'public': 'Public assets (Frontend)',
                'static': 'Static files',
                'templates': 'Template files',
                'components': 'React/Vue components',
                'pages': 'Next.js pages',
                'routes': 'Route definitions',
                'api': 'API endpoints',
                'models': 'Data models',
                'controllers': 'Controllers',
                'services': 'Service layer',
                'utils': 'Utility functions',
                'helpers': 'Helper functions'
            }
            
            found_directories = []
            for dir_name in os.listdir(self.working_directory):
                dir_path = os.path.join(self.working_directory, dir_name)
                if os.path.isdir(dir_path) and not dir_name.startswith('.'):
                    if dir_name in directory_indicators:
                        found_directories.append(f"📁 {dir_name} - {directory_indicators[dir_name]}")
                    else:
                        found_directories.append(f"📁 {dir_name}")
            
            # Count file types
            file_types = {}
            for root, dirs, files in os.walk(self.working_directory):
                # Skip hidden directories
                dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
                
                for file in files:
                    if file.startswith('.'):
                        continue
                    
                    _, ext = os.path.splitext(file)
                    if ext:
                        file_types[ext] = file_types.get(ext, 0) + 1
            
            # Determine primary technologies
            detected_techs = []
            for tech, indicators in project_indicators.items():
                if indicators:
                    detected_techs.append((tech, indicators))
            
            if detected_techs:
                analysis += "🔍 Detected Technologies:\n"
                for tech, indicators in detected_techs:
                    analysis += f"\n{tech}:\n"
                    for indicator in indicators:
                        analysis += f"  {indicator}\n"
                analysis += "\n"
            
            if found_directories:
                analysis += "📂 Project Structure:\n"
                for directory in found_directories[:15]:  # Limit output
                    analysis += f"  {directory}\n"
                if len(found_directories) > 15:
                    analysis += f"  ... and {len(found_directories) - 15} more directories\n"
                analysis += "\n"
            
            if file_types:
                analysis += "📊 File Types:\n"
                sorted_types = sorted(file_types.items(), key=lambda x: x[1], reverse=True)
                for ext, count in sorted_types[:10]:  # Top 10 file types
                    analysis += f"  {ext}: {count} files\n"
                analysis += "\n"
            
            # Project size metrics
            total_files = sum(file_types.values())
            analysis += "📈 Project Metrics:\n"
            analysis += f"  Total files: {total_files}\n"
            analysis += f"  Directory count: {len(found_directories)}\n"
            
            return analysis.strip()
            
        except Exception as e:
            return f"Error detecting project type: {str(e)}"
    
    def analyze_dependencies(self) -> str:
        """
        Analyze project dependencies and suggest improvements.
        
        Returns:
            Dependency analysis as formatted string
        """
        try:
            analysis = "Dependency Analysis:\n"
            analysis += "==================\n\n"
            
            # Python dependencies
            pyproject_path = os.path.join(self.working_directory, "pyproject.toml")
            requirements_path = os.path.join(self.working_directory, "requirements.txt")
            
            if os.path.exists(pyproject_path):
                analysis += "📦 Python Dependencies (pyproject.toml):\n"
                with open(pyproject_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Extract dependencies section
                    import re
                    deps = re.findall(r'"([^"]+)"', content)
                    if deps:
                        for dep in deps:
                            if '==' in dep or '>=' in dep:
                                analysis += f"  - {dep}\n"
                analysis += "\n"
            
            if os.path.exists(requirements_path):
                analysis += "📋 Requirements.txt:\n"
                with open(requirements_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    for line in lines:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            analysis += f"  - {line}\n"
                analysis += "\n"
            
            # Node.js dependencies
            package_path = os.path.join(self.working_directory, "package.json")
            if os.path.exists(package_path):
                try:
                    with open(package_path, 'r', encoding='utf-8') as f:
                        package_data = json.load(f)
                    
                    analysis += "📦 Node.js Project:\n"
                    if 'name' in package_data:
                        analysis += f"  Name: {package_data['name']}\n"
                    if 'version' in package_data:
                        analysis += f"  Version: {package_data['version']}\n"
                    
                    if 'dependencies' in package_data:
                        analysis += "  Dependencies:\n"
                        for dep, version in package_data['dependencies'].items():
                            analysis += f"    - {dep}: {version}\n"
                    
                    if 'devDependencies' in package_data:
                        analysis += "  Dev Dependencies:\n"
                        for dep, version in package_data['devDependencies'].items():
                            analysis += f"    - {dep}: {version}\n"
                    
                    analysis += "\n"
                except json.JSONDecodeError:
                    analysis += "⚠️  package.json exists but contains invalid JSON\n\n"
            
            # Security and best practices
            analysis += "🔒 Security & Best Practices:\n"
            
            # Check for .gitignore
            if os.path.exists(os.path.join(self.working_directory, ".gitignore")):
                analysis += "  ✓ .gitignore file present\n"
            else:
                analysis += "  ⚠️  No .gitignore file - consider adding one\n"
            
            # Check for README
            readme_files = ['README.md', 'README.txt', 'README.rst', 'readme.md']
            has_readme = any(os.path.exists(os.path.join(self.working_directory, rf)) for rf in readme_files)
            if has_readme:
                analysis += "  ✓ README file present\n"
            else:
                analysis += "  ⚠️  No README file - consider adding documentation\n"
            
            # Check for license
            license_files = ['LICENSE', 'LICENSE.txt', 'LICENSE.md', 'license.txt']
            has_license = any(os.path.exists(os.path.join(self.working_directory, lf)) for lf in license_files)
            if has_license:
                analysis += "  ✓ License file present\n"
            else:
                analysis += "  ⚠️  No license file found\n"
            
            return analysis.strip()
            
        except Exception as e:
            return f"Error analyzing dependencies: {str(e)}"
    
    def suggest_project_improvements(self) -> str:
        """
        Suggest improvements for the project structure and setup.
        
        Returns:
            Improvement suggestions as formatted string
        """
        try:
            suggestions = "Project Improvement Suggestions:\n"
            suggestions += "================================\n\n"
            
            improvements = []
            
            # Check for missing essential files
            if not os.path.exists(os.path.join(self.working_directory, "README.md")):
                improvements.append("📝 Create a README.md file to document your project")
            
            if not os.path.exists(os.path.join(self.working_directory, ".gitignore")):
                improvements.append("🚫 Add a .gitignore file to exclude unnecessary files from version control")
            
            # Python specific suggestions
            if os.path.exists(os.path.join(self.working_directory, "pyproject.toml")) or \
               any(f.endswith('.py') for f in os.listdir(self.working_directory)):
                
                if not os.path.exists(os.path.join(self.working_directory, "tests")):
                    improvements.append("🧪 Create a 'tests' directory for unit tests")
                
                if not os.path.exists(os.path.join(self.working_directory, "src")):
                    improvements.append("📁 Consider organizing code in a 'src' directory")
            
            # Node.js specific suggestions
            if os.path.exists(os.path.join(self.working_directory, "package.json")):
                try:
                    with open(os.path.join(self.working_directory, "package.json"), 'r') as f:
                        package_data = json.load(f)
                    
                    if 'scripts' not in package_data:
                        improvements.append("⚡ Add npm scripts for common tasks (build, test, start)")
                    
                    if 'description' not in package_data or not package_data.get('description'):
                        improvements.append("📄 Add a description to package.json")
                        
                except json.JSONDecodeError:
                    improvements.append("🔧 Fix invalid JSON in package.json")
            
            # General code quality suggestions
            python_files = []
            for root, dirs, files in os.walk(self.working_directory):
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                for file in files:
                    if file.endswith('.py'):
                        python_files.append(os.path.join(root, file))
            
            if python_files:
                # Check if any Python files are in root directory
                root_python_files = [f for f in python_files 
                                   if os.path.dirname(f) == self.working_directory]
                if len(root_python_files) > 3:
                    improvements.append("🗂️  Consider organizing Python files into modules/packages")
            
            # Documentation suggestions
            improvements.append("📚 Consider adding docstrings to functions and classes")
            improvements.append("🔧 Set up linting tools (flake8, black, pylint)")
            improvements.append("⚡ Add pre-commit hooks for code quality")
            improvements.append("🏷️  Use type hints for better code documentation")
            
            if improvements:
                for i, improvement in enumerate(improvements, 1):
                    suggestions += f"{i}. {improvement}\n"
            else:
                suggestions += "✅ Project structure looks good! No immediate improvements needed.\n"
            
            return suggestions.strip()
            
        except Exception as e:
            return f"Error generating suggestions: {str(e)}"
    
    def execute(self, function_name: str, **kwargs) -> str:
        """
        Execute a project detection function.
        
        Args:
            function_name: Name of the function to execute
            **kwargs: Function arguments
            
        Returns:
            Function result
        """
        if function_name == "detect_project_type":
            return self.detect_project_type()
        elif function_name == "analyze_dependencies":
            return self.analyze_dependencies()
        elif function_name == "suggest_project_improvements":
            return self.suggest_project_improvements()
        else:
            return f"Unknown function: {function_name}"
    
    def get_schema_detect_project_type(self) -> types.FunctionDeclaration:
        """Get function schema for detect_project_type."""
        return types.FunctionDeclaration(
            name="detect_project_type",
            description="Analyzes the project structure and detects the technology stack, file types, and project organization.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={},
            ),
        )
    
    def get_schema_analyze_dependencies(self) -> types.FunctionDeclaration:
        """Get function schema for analyze_dependencies."""
        return types.FunctionDeclaration(
            name="analyze_dependencies",
            description="Analyzes project dependencies from configuration files and provides security recommendations.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={},
            ),
        )
    
    def get_schema_suggest_project_improvements(self) -> types.FunctionDeclaration:
        """Get function schema for suggest_project_improvements."""
        return types.FunctionDeclaration(
            name="suggest_project_improvements",
            description="Suggests improvements for project structure, documentation, and best practices.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={},
            ),
        )