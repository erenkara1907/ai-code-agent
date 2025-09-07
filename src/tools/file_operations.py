"""
File Operations Tool for AI Code Agent
"""
import os
from google.genai import types


class FileOperations:
    """
    Handles all file-related operations for the AI agent.
    """
    
    def __init__(self, working_directory: str):
        """
        Initialize file operations with a working directory.
        
        Args:
            working_directory: Base directory for all file operations
        """
        self.working_directory = os.path.abspath(working_directory)
    
    def list_files(self, directory: str = ".") -> str:
        """
        List files and directories in the specified path.
        
        Args:
            directory: Directory to list (relative to working directory)
            
        Returns:
            String containing file listing with sizes and types
        """
        try:
            if directory == ".":
                abs_directory = self.working_directory
            else:
                abs_directory = os.path.join(self.working_directory, directory)
            
            if not os.path.exists(abs_directory):
                return f'Error: Directory "{directory}" does not exist'
            
            if not abs_directory.startswith(self.working_directory):
                return f'Error: "{directory}" is outside the working directory'

            result = f"Contents of {directory}:\n"
            
            try:
                contents = os.listdir(abs_directory)
                if not contents:
                    return f"Directory {directory} is empty"
                
                for item in sorted(contents):
                    item_path = os.path.join(abs_directory, item)
                    is_dir = os.path.isdir(item_path)
                    try:
                        size = os.path.getsize(item_path)
                        result += f"- {item}: {'directory' if is_dir else f'{size} bytes'}\n"
                    except OSError:
                        result += f"- {item}: {'directory' if is_dir else 'file (size unknown)'}\n"
                
                return result.strip()
                
            except PermissionError:
                return f"Error: Permission denied accessing {directory}"
                
        except Exception as e:
            return f"Error listing files: {str(e)}"
    
    def read_file(self, file_path: str) -> str:
        """
        Read contents of a file.
        
        Args:
            file_path: Path to the file (relative to working directory)
            
        Returns:
            File contents or error message
        """
        try:
            abs_path = os.path.abspath(os.path.join(self.working_directory, file_path))
            
            if not abs_path.startswith(self.working_directory):
                return f'Error: "{file_path}" is outside the working directory'
            
            if not os.path.exists(abs_path):
                return f'Error: File "{file_path}" does not exist'
            
            if not os.path.isfile(abs_path):
                return f'Error: "{file_path}" is not a file'
            
            try:
                with open(abs_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if not content.strip():
                        return f'File "{file_path}" is empty'
                    return content
            except UnicodeDecodeError:
                return f'Error: "{file_path}" is not a text file or has encoding issues'
            except PermissionError:
                return f'Error: Permission denied reading "{file_path}"'
                
        except Exception as e:
            return f"Error reading file: {str(e)}"
    
    def write_file(self, file_path: str, content: str, create_dirs: bool = True) -> str:
        """
        Write content to a file.
        
        Args:
            file_path: Path to the file (relative to working directory)
            content: Content to write
            create_dirs: Whether to create parent directories if they don't exist
            
        Returns:
            Success message or error message
        """
        try:
            abs_path = os.path.abspath(os.path.join(self.working_directory, file_path))
            
            if not abs_path.startswith(self.working_directory):
                return f'Error: "{file_path}" is outside the working directory'
            
            # Create parent directories if needed
            if create_dirs:
                parent_dir = os.path.dirname(abs_path)
                if parent_dir and not os.path.exists(parent_dir):
                    try:
                        os.makedirs(parent_dir, exist_ok=True)
                    except PermissionError:
                        return f'Error: Permission denied creating directory for "{file_path}"'
            
            try:
                with open(abs_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                file_size = len(content.encode('utf-8'))
                return f'Successfully wrote {file_size} bytes to "{file_path}"'
                
            except PermissionError:
                return f'Error: Permission denied writing to "{file_path}"'
            except OSError as e:
                return f'Error: Could not write to "{file_path}": {str(e)}'
                
        except Exception as e:
            return f"Error writing file: {str(e)}"
    
    def search_in_files(self, pattern: str, file_extension: str = "", max_results: int = 50) -> str:
        """
        Search for a pattern in files within the working directory.
        
        Args:
            pattern: Text pattern to search for
            file_extension: File extension to filter by (e.g., ".py", ".js")
            max_results: Maximum number of results to return
            
        Returns:
            Search results as formatted string
        """
        try:
            results = []
            searched_files = 0
            
            for root, dirs, files in os.walk(self.working_directory):
                # Skip .git, .venv, __pycache__ directories
                dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
                
                for file in files:
                    if file_extension and not file.endswith(file_extension):
                        continue
                    
                    if file.startswith('.'):
                        continue
                        
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, self.working_directory)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            lines = content.split('\n')
                            
                            for line_num, line in enumerate(lines, 1):
                                if pattern.lower() in line.lower():
                                    results.append({
                                        'file': rel_path,
                                        'line': line_num,
                                        'content': line.strip()
                                    })
                                    
                                    if len(results) >= max_results:
                                        break
                            
                            searched_files += 1
                            if len(results) >= max_results:
                                break
                                
                    except (UnicodeDecodeError, PermissionError):
                        continue
                
                if len(results) >= max_results:
                    break
            
            if not results:
                return f"No matches found for '{pattern}' in {searched_files} files"
            
            result_text = f"Search results for '{pattern}':\n"
            result_text += f"Found {len(results)} matches in {searched_files} files searched\n\n"
            
            for match in results:
                result_text += f"{match['file']}:{match['line']}: {match['content']}\n"
            
            return result_text.strip()
            
        except Exception as e:
            return f"Error searching files: {str(e)}"
    
    def create_directory(self, directory_path: str) -> str:
        """
        Create a new directory.
        
        Args:
            directory_path: Path to the directory to create
            
        Returns:
            Success or error message
        """
        try:
            abs_path = os.path.abspath(os.path.join(self.working_directory, directory_path))
            
            if not abs_path.startswith(self.working_directory):
                return f'Error: "{directory_path}" is outside the working directory'
            
            if os.path.exists(abs_path):
                return f'Error: Directory "{directory_path}" already exists'
            
            os.makedirs(abs_path, exist_ok=True)
            return f'Successfully created directory "{directory_path}"'
            
        except Exception as e:
            return f"Error creating directory: {str(e)}"
    
    def get_file_info(self, file_path: str) -> str:
        """
        Get detailed information about a file or directory.
        
        Args:
            file_path: Path to the file or directory
            
        Returns:
            File information as formatted string
        """
        try:
            abs_path = os.path.abspath(os.path.join(self.working_directory, file_path))
            
            if not abs_path.startswith(self.working_directory):
                return f'Error: "{file_path}" is outside the working directory'
            
            if not os.path.exists(abs_path):
                return f'Error: "{file_path}" does not exist'
            
            stat = os.stat(abs_path)
            is_dir = os.path.isdir(abs_path)
            
            import time
            
            info = f"Information for {file_path}:\n"
            info += f"Type: {'Directory' if is_dir else 'File'}\n"
            info += f"Size: {stat.st_size} bytes\n"
            info += f"Modified: {time.ctime(stat.st_mtime)}\n"
            info += f"Created: {time.ctime(stat.st_ctime)}\n"
            
            if not is_dir and file_path.endswith(('.py', '.js', '.ts', '.java', '.cpp', '.c')):
                # Count lines for code files
                try:
                    with open(abs_path, 'r', encoding='utf-8') as f:
                        lines = len(f.readlines())
                        info += f"Lines: {lines}\n"
                except (UnicodeDecodeError, PermissionError):
                    pass
            
            return info.strip()
            
        except Exception as e:
            return f"Error getting file info: {str(e)}"

    def execute(self, function_name: str, **kwargs) -> str:
        """
        Execute a file operation function.
        
        Args:
            function_name: Name of the function to execute
            **kwargs: Function arguments
            
        Returns:
            Function result
        """
        if function_name == "list_files":
            return self.list_files(kwargs.get("directory", "."))
        elif function_name == "read_file":
            return self.read_file(kwargs.get("file_path", ""))
        elif function_name == "write_file":
            return self.write_file(
                kwargs.get("file_path", ""),
                kwargs.get("content", ""),
                kwargs.get("create_dirs", True)
            )
        elif function_name == "search_in_files":
            return self.search_in_files(
                kwargs.get("pattern", ""),
                kwargs.get("file_extension", ""),
                kwargs.get("max_results", 50)
            )
        elif function_name == "create_directory":
            return self.create_directory(kwargs.get("directory_path", ""))
        elif function_name == "get_file_info":
            return self.get_file_info(kwargs.get("file_path", ""))
        else:
            return f"Unknown function: {function_name}"

    def get_schema_list_files(self) -> types.FunctionDeclaration:
        """Get function schema for list_files."""
        return types.FunctionDeclaration(
            name="list_files",
            description="Lists files and directories in the specified path with their sizes and types.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "directory": types.Schema(
                        type=types.Type.STRING,
                        description="Directory to list (relative to working directory). Defaults to current directory.",
                    ),
                },
            ),
        )
    
    def get_schema_read_file(self) -> types.FunctionDeclaration:
        """Get function schema for read_file."""
        return types.FunctionDeclaration(
            name="read_file",
            description="Reads and returns the contents of a text file.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "file_path": types.Schema(
                        type=types.Type.STRING,
                        description="Path to the file to read (relative to working directory).",
                    ),
                },
                required=["file_path"],
            ),
        )
    
    def get_schema_write_file(self) -> types.FunctionDeclaration:
        """Get function schema for write_file."""
        return types.FunctionDeclaration(
            name="write_file",
            description="Writes content to a file, creating directories if needed.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "file_path": types.Schema(
                        type=types.Type.STRING,
                        description="Path to the file to write (relative to working directory).",
                    ),
                    "content": types.Schema(
                        type=types.Type.STRING,
                        description="Content to write to the file.",
                    ),
                    "create_dirs": types.Schema(
                        type=types.Type.BOOLEAN,
                        description="Whether to create parent directories if they don't exist. Defaults to True.",
                    ),
                },
                required=["file_path", "content"],
            ),
        )
    
    def get_schema_search_in_files(self) -> types.FunctionDeclaration:
        """Get function schema for search_in_files."""
        return types.FunctionDeclaration(
            name="search_in_files",
            description="Searches for a text pattern in files within the project directory.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "pattern": types.Schema(
                        type=types.Type.STRING,
                        description="Text pattern to search for in files.",
                    ),
                    "file_extension": types.Schema(
                        type=types.Type.STRING,
                        description="File extension to filter by (e.g., '.py', '.js'). Leave empty to search all files.",
                    ),
                    "max_results": types.Schema(
                        type=types.Type.INTEGER,
                        description="Maximum number of search results to return. Defaults to 50.",
                    ),
                },
                required=["pattern"],
            ),
        )
    
    def get_schema_create_directory(self) -> types.FunctionDeclaration:
        """Get function schema for create_directory."""
        return types.FunctionDeclaration(
            name="create_directory",
            description="Creates a new directory in the project.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "directory_path": types.Schema(
                        type=types.Type.STRING,
                        description="Path to the directory to create (relative to working directory).",
                    ),
                },
                required=["directory_path"],
            ),
        )
    
    def get_schema_get_file_info(self) -> types.FunctionDeclaration:
        """Get function schema for get_file_info."""
        return types.FunctionDeclaration(
            name="get_file_info",
            description="Gets detailed information about a file or directory including size, modification time, and line count for code files.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "file_path": types.Schema(
                        type=types.Type.STRING,
                        description="Path to the file or directory to get info about (relative to working directory).",
                    ),
                },
                required=["file_path"],
            ),
        )