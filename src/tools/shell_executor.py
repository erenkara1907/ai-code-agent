"""
Shell Executor Tool for AI Code Agent
"""
import os
import subprocess
import shlex
from google.genai import types


class ShellExecutor:
    """
    Handles safe shell command execution for the AI agent.
    """
    
    # Commands that are considered safe to run
    SAFE_COMMANDS = {
        'ls', 'dir', 'pwd', 'whoami', 'date', 'echo', 'cat', 'head', 'tail',
        'grep', 'find', 'wc', 'sort', 'uniq', 'diff', 'file', 'which', 'where',
        'python', 'python3', 'pip', 'pip3', 'node', 'npm', 'git', 'curl', 'wget',
        'make', 'cmake', 'gcc', 'g++', 'javac', 'java', 'go', 'cargo', 'rustc'
    }
    
    # Commands that should never be executed
    DANGEROUS_COMMANDS = {
        'rm', 'del', 'rmdir', 'format', 'fdisk', 'mkfs', 'dd', 'sudo', 'su',
        'chmod', 'chown', 'passwd', 'shutdown', 'reboot', 'halt', 'kill', 'killall'
    }
    
    def __init__(self, working_directory: str):
        """
        Initialize shell executor with a working directory.
        
        Args:
            working_directory: Base directory for command execution
        """
        self.working_directory = os.path.abspath(working_directory)
    
    def is_command_safe(self, command: str) -> tuple[bool, str]:
        """
        Check if a command is safe to execute.
        
        Args:
            command: Command string to check
            
        Returns:
            Tuple of (is_safe, reason)
        """
        try:
            # Parse the command to get the base command
            parts = shlex.split(command.strip())
            if not parts:
                return False, "Empty command"
            
            base_command = parts[0].lower()
            
            # Remove path if present
            if '/' in base_command or '\\' in base_command:
                base_command = os.path.basename(base_command)
            
            # Check for dangerous commands
            if base_command in self.DANGEROUS_COMMANDS:
                return False, f"Command '{base_command}' is not allowed for security reasons"
            
            # Check for shell operators that could be dangerous
            dangerous_operators = ['>', '>>', '|', '&', ';', '&&', '||', '$', '`']
            for op in dangerous_operators:
                if op in command:
                    return False, f"Shell operator '{op}' is not allowed for security reasons"
            
            # Allow safe commands
            if base_command in self.SAFE_COMMANDS:
                return True, "Command is in safe list"
            
            # For unknown commands, be cautious
            return False, f"Command '{base_command}' is not in the approved safe list"
            
        except Exception as e:
            return False, f"Error parsing command: {str(e)}"
    
    def run_command(self, command: str, timeout: int = 30) -> str:
        """
        Execute a shell command safely.
        
        Args:
            command: Command to execute
            timeout: Maximum execution time in seconds
            
        Returns:
            Command output or error message
        """
        try:
            # Check if command is safe
            is_safe, reason = self.is_command_safe(command)
            if not is_safe:
                return f"Error: {reason}"
            
            # Execute the command
            try:
                result = subprocess.run(
                    command,
                    shell=True,
                    cwd=self.working_directory,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    check=False  # Don't raise exception on non-zero exit
                )
                
                # Combine stdout and stderr
                output = ""
                if result.stdout:
                    output += result.stdout
                if result.stderr:
                    if output:
                        output += "\n--- STDERR ---\n"
                    output += result.stderr
                
                if not output.strip():
                    if result.returncode == 0:
                        output = "Command executed successfully (no output)"
                    else:
                        output = f"Command failed with exit code {result.returncode}"
                
                return output.strip()
                
            except subprocess.TimeoutExpired:
                return f"Error: Command timed out after {timeout} seconds"
            except FileNotFoundError:
                return f"Error: Command not found: {command.split()[0]}"
            except PermissionError:
                return f"Error: Permission denied executing command"
            except Exception as e:
                return f"Error executing command: {str(e)}"
                
        except Exception as e:
            return f"Error: {str(e)}"
    
    def execute(self, function_name: str, **kwargs) -> str:
        """
        Execute a shell operation function.
        
        Args:
            function_name: Name of the function to execute
            **kwargs: Function arguments
            
        Returns:
            Function result
        """
        if function_name == "run_command":
            return self.run_command(
                kwargs.get("command", ""),
                kwargs.get("timeout", 30)
            )
        else:
            return f"Unknown function: {function_name}"
    
    def get_schema_run_command(self) -> types.FunctionDeclaration:
        """Get function schema for run_command."""
        return types.FunctionDeclaration(
            name="run_command",
            description="Execute a safe shell command in the working directory. Only approved safe commands are allowed.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "command": types.Schema(
                        type=types.Type.STRING,
                        description="Shell command to execute. Must be from the approved safe commands list.",
                    ),
                    "timeout": types.Schema(
                        type=types.Type.INTEGER,
                        description="Maximum execution time in seconds. Defaults to 30.",
                    ),
                },
                required=["command"],
            ),
        )