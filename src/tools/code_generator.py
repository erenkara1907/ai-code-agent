"""
Code Generator Tool for AI Code Agent
"""
import os
from google.genai import types


class CodeGenerator:
    """
    Handles smart code generation tasks for the AI agent.
    """
    
    def __init__(self, working_directory: str):
        """
        Initialize code generator with a working directory.
        
        Args:
            working_directory: Base directory for code generation
        """
        self.working_directory = os.path.abspath(working_directory)
    
    def generate_readme(self, project_name: str = "", description: str = "") -> str:
        """
        Generate a README.md file for the project.
        
        Args:
            project_name: Name of the project
            description: Brief description of the project
            
        Returns:
            Generated README content
        """
        try:
            # Auto-detect project name from directory if not provided
            if not project_name:
                project_name = os.path.basename(self.working_directory)
            
            # Auto-detect project type for better README
            project_type = self._detect_simple_project_type()
            
            readme_content = f"""# {project_name}

{description if description else "A brief description of your project."}

## Features

- Feature 1
- Feature 2
- Feature 3

## Installation

"""
            
            # Add installation instructions based on project type
            if project_type == "python":
                readme_content += """### Python Project

```bash
# Clone the repository
git clone <repository-url>
cd {project_name}

# Install dependencies
pip install -r requirements.txt
# or
pip install -e .

# Run the project
python main.py
```

## Development

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest

# Run linting
flake8 src/
black src/
```
""".format(project_name=project_name.lower().replace(' ', '-'))
            
            elif project_type == "nodejs":
                readme_content += """### Node.js Project

```bash
# Clone the repository
git clone <repository-url>
cd {project_name}

# Install dependencies
npm install

# Run the project
npm start

# Run in development mode
npm run dev
```

## Development

```bash
# Run tests
npm test

# Build for production
npm run build

# Run linting
npm run lint
```
""".format(project_name=project_name.lower().replace(' ', '-'))
            
            else:
                readme_content += """```bash
# Clone the repository
git clone <repository-url>
cd {project_name}

# Follow installation instructions specific to your project
```
""".format(project_name=project_name.lower().replace(' ', '-'))
            
            readme_content += """
## Usage

Provide examples of how to use your project:

```bash
# Example command
./your-command --option value
```

## Configuration

Describe any configuration options or environment variables needed.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact

Your Name - your.email@example.com

Project Link: [https://github.com/yourusername/{project_name}](https://github.com/yourusername/{project_name})
""".format(project_name=project_name.lower().replace(' ', '-'))
            
            return readme_content.strip()
            
        except Exception as e:
            return f"Error generating README: {str(e)}"
    
    def generate_gitignore(self, project_type: str = "auto") -> str:
        """
        Generate a .gitignore file based on project type.
        
        Args:
            project_type: Type of project (python, nodejs, java, etc.) or "auto" to detect
            
        Returns:
            Generated .gitignore content
        """
        try:
            if project_type == "auto":
                project_type = self._detect_simple_project_type()
            
            gitignore_content = "# General\n"
            gitignore_content += ".DS_Store\n"
            gitignore_content += "*.log\n"
            gitignore_content += "*.tmp\n"
            gitignore_content += ".env\n"
            gitignore_content += ".env.local\n\n"
            
            if project_type == "python":
                gitignore_content += """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# PyInstaller
*.manifest
*.spec

# Installer logs
pip-log.txt
pip-delete-this-directory.txt

# Unit test / coverage reports
htmlcov/
.tox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
.hypothesis/
.pytest_cache/

# Virtual environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# Jupyter Notebook
.ipynb_checkpoints

# pyenv
.python-version

# mypy
.mypy_cache/
.dmypy.json
dmypy.json
"""
            
            elif project_type == "nodejs":
                gitignore_content += """# Node.js
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.npm
.eslintcache

# Runtime data
pids
*.pid
*.seed
*.pid.lock

# Coverage directory used by tools like istanbul
coverage/
.nyc_output

# Grunt intermediate storage
.grunt

# Bower dependency directory
bower_components

# node-waf configuration
.lock-wscript

# Compiled binary addons
build/Release

# Dependency directories
node_modules/
jspm_packages/

# Optional npm cache directory
.npm

# Optional REPL history
.node_repl_history

# Output of 'npm pack'
*.tgz

# Yarn Integrity file
.yarn-integrity

# dotenv environment variables file
.env
.env.test

# parcel-bundler cache
.cache
.parcel-cache

# next.js build output
.next

# nuxt.js build output
.nuxt

# vuepress build output
.vuepress/dist

# Serverless directories
.serverless

# IDE
.vscode/
.idea/
"""
            
            elif project_type == "java":
                gitignore_content += """# Java
*.class
*.war
*.ear
*.jar
hs_err_pid*

# Maven
target/
pom.xml.tag
pom.xml.releaseBackup
pom.xml.versionsBackup
pom.xml.next
release.properties

# Gradle
.gradle/
build/
!gradle-wrapper.jar

# IntelliJ IDEA
.idea/
*.iml
*.iws
*.ipr
out/

# Eclipse
.metadata
bin/
tmp/
*.tmp
*.bak
*.swp
*~.nib
local.properties
.settings/
.loadpath
.recommenders
.project
.classpath

# NetBeans
/nbproject/private/
/build/
/nbbuild/
/dist/
/nbdist/
/.nb-gradle/
"""
            
            else:
                gitignore_content += """# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Build artifacts
build/
dist/
target/
out/
"""
            
            return gitignore_content.strip()
            
        except Exception as e:
            return f"Error generating .gitignore: {str(e)}"
    
    def generate_python_module(self, module_name: str, class_name: str = "", 
                             functions: str = "") -> str:
        """
        Generate a Python module with basic structure.
        
        Args:
            module_name: Name of the module
            class_name: Optional class name to include
            functions: Comma-separated list of function names
            
        Returns:
            Generated Python module content
        """
        try:
            content = f'"""\n{module_name.title()} Module\n\nDescription of the module\'s purpose.\n"""\n\n'
            
            # Add imports section
            content += "# Standard library imports\n"
            content += "import os\n"
            content += "from typing import Optional, List, Dict, Any\n\n"
            
            # Add class if specified
            if class_name:
                content += f"class {class_name}:\n"
                content += f'    """\n    {class_name} class for handling {module_name.lower()} operations.\n    """\n\n'
                content += "    def __init__(self):\n"
                content += '        """Initialize the class."""\n'
                content += "        pass\n\n"
                
                # Add some basic methods
                content += "    def __str__(self) -> str:\n"
                content += f'        """String representation of {class_name}."""\n'
                content += f'        return f"{class_name}()"\n\n'
                
                content += "    def __repr__(self) -> str:\n"
                content += f'        """Detailed representation of {class_name}."""\n'
                content += "        return self.__str__()\n\n"
            
            # Add functions if specified
            if functions:
                func_list = [f.strip() for f in functions.split(',') if f.strip()]
                for func_name in func_list:
                    content += f"def {func_name}() -> None:\n"
                    content += f'    """\n    {func_name.replace("_", " ").title()} function.\n    \n    TODO: Implement this function.\n    """\n'
                    content += "    pass\n\n"
            
            # Add main block
            content += 'if __name__ == "__main__":\n'
            if class_name:
                content += f"    # Example usage\n"
                content += f"    {class_name.lower()}_instance = {class_name}()\n"
                content += f"    print({class_name.lower()}_instance)\n"
            else:
                content += "    # Example usage\n"
                content += "    print(f'Running {module_name} module')\n"
            
            return content.strip()
            
        except Exception as e:
            return f"Error generating Python module: {str(e)}"
    
    def generate_test_file(self, module_name: str, test_type: str = "unittest") -> str:
        """
        Generate a test file for a Python module.
        
        Args:
            module_name: Name of the module to test
            test_type: Type of test framework (unittest, pytest)
            
        Returns:
            Generated test file content
        """
        try:
            if test_type == "pytest":
                content = f'"""\nTests for {module_name} module using pytest.\n"""\n\n'
                content += "import pytest\n"
                content += f"from {module_name} import *\n\n\n"
                
                content += "class Test" + module_name.title().replace("_", "") + ":\n"
                content += f'    """Test class for {module_name} module."""\n\n'
                
                content += "    def setup_method(self):\n"
                content += '        """Set up test fixtures before each test method."""\n'
                content += "        pass\n\n"
                
                content += "    def teardown_method(self):\n"
                content += '        """Clean up after each test method."""\n'
                content += "        pass\n\n"
                
                content += "    def test_example(self):\n"
                content += '        """Example test case."""\n'
                content += "        # Arrange\n"
                content += "        expected = True\n\n"
                content += "        # Act\n"
                content += "        result = True  # Replace with actual function call\n\n"
                content += "        # Assert\n"
                content += "        assert result == expected\n\n"
                
                content += "    def test_edge_case(self):\n"
                content += '        """Test edge cases."""\n'
                content += "        # Test with empty input\n"
                content += "        # Test with invalid input\n"
                content += "        # Test boundary conditions\n"
                content += "        pass\n\n"
                
                content += "    def test_error_handling(self):\n"
                content += '        """Test error handling."""\n'
                content += "        with pytest.raises(ValueError):\n"
                content += "            # Code that should raise ValueError\n"
                content += "            pass\n"
            
            else:  # unittest
                content = f'"""\nTests for {module_name} module using unittest.\n"""\n\n'
                content += "import unittest\n"
                content += f"from {module_name} import *\n\n\n"
                
                content += "class Test" + module_name.title().replace("_", "") + "(unittest.TestCase):\n"
                content += f'    """Test class for {module_name} module."""\n\n'
                
                content += "    def setUp(self):\n"
                content += '        """Set up test fixtures before each test method."""\n'
                content += "        pass\n\n"
                
                content += "    def tearDown(self):\n"
                content += '        """Clean up after each test method."""\n'
                content += "        pass\n\n"
                
                content += "    def test_example(self):\n"
                content += '        """Example test case."""\n'
                content += "        # Arrange\n"
                content += "        expected = True\n\n"
                content += "        # Act\n"
                content += "        result = True  # Replace with actual function call\n\n"
                content += "        # Assert\n"
                content += "        self.assertEqual(result, expected)\n\n"
                
                content += "    def test_edge_cases(self):\n"
                content += '        """Test edge cases."""\n'
                content += "        # Test with empty input\n"
                content += "        # Test with invalid input\n"
                content += "        # Test boundary conditions\n"
                content += "        pass\n\n"
                
                content += "    def test_error_handling(self):\n"
                content += '        """Test error handling."""\n'
                content += "        with self.assertRaises(ValueError):\n"
                content += "            # Code that should raise ValueError\n"
                content += "            pass\n\n"
                
                content += 'if __name__ == "__main__":\n'
                content += "    unittest.main()\n"
            
            return content.strip()
            
        except Exception as e:
            return f"Error generating test file: {str(e)}"
    
    def _detect_simple_project_type(self) -> str:
        """
        Simple project type detection helper.
        
        Returns:
            Detected project type as string
        """
        if os.path.exists(os.path.join(self.working_directory, "pyproject.toml")) or \
           os.path.exists(os.path.join(self.working_directory, "requirements.txt")):
            return "python"
        elif os.path.exists(os.path.join(self.working_directory, "package.json")):
            return "nodejs"
        elif os.path.exists(os.path.join(self.working_directory, "pom.xml")) or \
             os.path.exists(os.path.join(self.working_directory, "build.gradle")):
            return "java"
        else:
            return "generic"
    
    def execute(self, function_name: str, **kwargs) -> str:
        """
        Execute a code generation function.
        
        Args:
            function_name: Name of the function to execute
            **kwargs: Function arguments
            
        Returns:
            Function result
        """
        if function_name == "generate_readme":
            return self.generate_readme(
                kwargs.get("project_name", ""),
                kwargs.get("description", "")
            )
        elif function_name == "generate_gitignore":
            return self.generate_gitignore(kwargs.get("project_type", "auto"))
        elif function_name == "generate_python_module":
            return self.generate_python_module(
                kwargs.get("module_name", ""),
                kwargs.get("class_name", ""),
                kwargs.get("functions", "")
            )
        elif function_name == "generate_test_file":
            return self.generate_test_file(
                kwargs.get("module_name", ""),
                kwargs.get("test_type", "unittest")
            )
        else:
            return f"Unknown function: {function_name}"
    
    def get_schema_generate_readme(self) -> types.FunctionDeclaration:
        """Get function schema for generate_readme."""
        return types.FunctionDeclaration(
            name="generate_readme",
            description="Generates a comprehensive README.md file for the project with installation instructions and documentation structure.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "project_name": types.Schema(
                        type=types.Type.STRING,
                        description="Name of the project. If empty, will use directory name.",
                    ),
                    "description": types.Schema(
                        type=types.Type.STRING,
                        description="Brief description of what the project does.",
                    ),
                },
            ),
        )
    
    def get_schema_generate_gitignore(self) -> types.FunctionDeclaration:
        """Get function schema for generate_gitignore."""
        return types.FunctionDeclaration(
            name="generate_gitignore",
            description="Generates a .gitignore file appropriate for the project type (Python, Node.js, Java, etc.).",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "project_type": types.Schema(
                        type=types.Type.STRING,
                        description="Type of project: 'python', 'nodejs', 'java', or 'auto' to detect automatically.",
                    ),
                },
            ),
        )
    
    def get_schema_generate_python_module(self) -> types.FunctionDeclaration:
        """Get function schema for generate_python_module."""
        return types.FunctionDeclaration(
            name="generate_python_module",
            description="Generates a Python module with proper structure, docstrings, and optional class and functions.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "module_name": types.Schema(
                        type=types.Type.STRING,
                        description="Name of the Python module to generate.",
                    ),
                    "class_name": types.Schema(
                        type=types.Type.STRING,
                        description="Optional class name to include in the module.",
                    ),
                    "functions": types.Schema(
                        type=types.Type.STRING,
                        description="Comma-separated list of function names to include in the module.",
                    ),
                },
                required=["module_name"],
            ),
        )
    
    def get_schema_generate_test_file(self) -> types.FunctionDeclaration:
        """Get function schema for generate_test_file."""
        return types.FunctionDeclaration(
            name="generate_test_file",
            description="Generates a test file for a Python module with proper test structure and examples.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "module_name": types.Schema(
                        type=types.Type.STRING,
                        description="Name of the module to create tests for.",
                    ),
                    "test_type": types.Schema(
                        type=types.Type.STRING,
                        description="Test framework to use: 'unittest' or 'pytest'. Defaults to 'unittest'.",
                    ),
                },
                required=["module_name"],
            ),
        )