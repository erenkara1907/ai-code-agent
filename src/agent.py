"""
AI Code Agent - Main Agent Class
"""
import os
from typing import List, Optional
from dotenv import load_dotenv
from google import genai
from google.genai import types

from .tools.file_operations import FileOperations
from .tools.shell_executor import ShellExecutor
from .tools.code_analyzer import CodeAnalyzer
from .tools.project_detector import ProjectDetector
from .tools.code_generator import CodeGenerator


class CodeAgent:
    """
    Main AI Code Agent class that handles user interactions and tool execution.
    """
    
    def __init__(self, api_key: Optional[str] = None, working_dir: str = "."):
        """
        Initialize the Code Agent.
        
        Args:
            api_key: Gemini API key. If None, will load from environment
            working_dir: Working directory for file operations
        """
        load_dotenv()
        
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
            
        self.working_dir = os.path.abspath(working_dir)
        self.client = genai.Client(api_key=self.api_key)
        
        # Initialize tools
        self.file_ops = FileOperations(self.working_dir)
        self.shell_exec = ShellExecutor(self.working_dir)
        self.code_analyzer = CodeAnalyzer(self.working_dir)
        self.project_detector = ProjectDetector(self.working_dir)
        self.code_generator = CodeGenerator(self.working_dir)
        
        # Setup system prompt
        self.system_prompt = """
        You are an AI coding agent. You have access to functions that you MUST use to complete tasks.

        CRITICAL RULES:
        1. NEVER just describe or explain what you would do
        2. ALWAYS immediately call the appropriate functions
        3. Do NOT ask for permission - execute functions directly
        4. Do NOT provide step-by-step plans without executing them

        When user asks to "analyze project":
        - IMMEDIATELY call detect_project_type()
        - IMMEDIATELY call analyze_dependencies() 
        - IMMEDIATELY call list_files()
        - IMMEDIATELY call suggest_project_improvements()

        When user asks to "read/check a file":
        - IMMEDIATELY call read_file() with the filename

        When user asks to "generate something":
        - IMMEDIATELY call the appropriate generate_* function

        WRONG RESPONSE: "I will analyze your project by calling these functions..."
        CORRECT RESPONSE: [Actually calls the functions and shows results]

        You are a DOER, not a PLANNER. Execute functions first, explain after.
        """
        
        # Available functions for the AI
        self.available_functions = types.Tool(
            function_declarations=[
                # File Operations
                self.file_ops.get_schema_list_files(),
                self.file_ops.get_schema_read_file(),
                self.file_ops.get_schema_write_file(),
                self.file_ops.get_schema_search_in_files(),
                self.file_ops.get_schema_create_directory(),
                self.file_ops.get_schema_get_file_info(),
                
                # Shell Execution
                self.shell_exec.get_schema_run_command(),
                
                # Code Analysis
                self.code_analyzer.get_schema_analyze_python_file(),
                self.code_analyzer.get_schema_detect_code_issues(),
                self.code_analyzer.get_schema_get_project_dependencies(),
                
                # Project Detection
                self.project_detector.get_schema_detect_project_type(),
                self.project_detector.get_schema_analyze_dependencies(),
                self.project_detector.get_schema_suggest_project_improvements(),
                
                # Code Generation
                self.code_generator.get_schema_generate_readme(),
                self.code_generator.get_schema_generate_gitignore(),
                self.code_generator.get_schema_generate_python_module(),
                self.code_generator.get_schema_generate_test_file(),
            ]
        )
        
        self.config = types.GenerateContentConfig(
            tools=[self.available_functions],
            system_instruction=self.system_prompt
        )
        
        self.messages: List[types.Content] = []
    
    def load_conversation_history(self, message_history: List[dict], max_messages: int = 10):
        """
        Load conversation history from saved data with token efficiency.
        
        Args:
            message_history: List of message dictionaries
            max_messages: Maximum number of recent messages to load
        """
        try:
            self.messages = []
            
            # Only load the most recent messages to save tokens
            recent_messages = message_history[-max_messages:] if len(message_history) > max_messages else message_history
            
            for msg_data in recent_messages:
                if msg_data.get('role') and msg_data.get('parts'):
                    parts = []
                    for part_data in msg_data['parts']:
                        if 'text' in part_data:
                            # Truncate very long messages to save tokens
                            text = part_data['text']
                            if len(text) > 1000:
                                text = text[:1000] + "... [truncated]"
                            parts.append(types.Part(text=text))
                        elif 'function_call' in part_data:
                            # Skip function calls in history to avoid re-execution
                            continue
                        elif 'function_response' in part_data:
                            # Skip function responses in history
                            continue
                    
                    if parts:  # Only add messages that have valid parts
                        content = types.Content(role=msg_data['role'], parts=parts)
                        self.messages.append(content)
        except Exception:
            # If loading fails, start fresh
            self.messages = []
    
    def export_conversation_history(self) -> List[dict]:
        """
        Export conversation history for saving.
        
        Returns:
            List of message dictionaries that can be serialized
        """
        try:
            history = []
            for message in self.messages:
                msg_dict = {
                    'role': message.role,
                    'parts': []
                }
                
                for part in message.parts:
                    if hasattr(part, 'text') and part.text:
                        msg_dict['parts'].append({'text': part.text})
                    # Skip function calls and responses for cleaner history
                
                if msg_dict['parts']:  # Only save messages with content
                    history.append(msg_dict)
            
            return history
        except Exception:
            return []
    
    def execute_function(self, function_call_part, verbose: bool = False) -> types.Content:
        """
        Execute a function call from the AI model.
        
        Args:
            function_call_part: Function call from Gemini
            verbose: Whether to print detailed logs
            
        Returns:
            Response content for the conversation
        """
        if verbose:
            print(f"🔧 Calling function: {function_call_part.name}({function_call_part.args})")
        else:
            print(f"⚡ {function_call_part.name}")
        
        result = ""
        
        # Route function calls to appropriate tools
        if function_call_part.name in ["list_files", "read_file", "write_file", 
                                        "search_in_files", "create_directory", "get_file_info"]:
            result = self.file_ops.execute(function_call_part.name, **function_call_part.args)
        elif function_call_part.name == "run_command":
            result = self.shell_exec.execute(function_call_part.name, **function_call_part.args)
        elif function_call_part.name in ["analyze_python_file", "detect_code_issues", "get_project_dependencies"]:
            result = self.code_analyzer.execute(function_call_part.name, **function_call_part.args)
        elif function_call_part.name in ["detect_project_type", "analyze_dependencies", "suggest_project_improvements"]:
            result = self.project_detector.execute(function_call_part.name, **function_call_part.args)
        elif function_call_part.name in ["generate_readme", "generate_gitignore", 
                                          "generate_python_module", "generate_test_file"]:
            result = self.code_generator.execute(function_call_part.name, **function_call_part.args)
        else:
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=function_call_part.name,
                        response={"error": f"Unknown function: {function_call_part.name}"},
                    )
                ],
            )
        
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"result": result},
                )
            ],
        )
    
    def chat(self, message: str, verbose: bool = False, max_iterations: int = 20) -> str:
        """
        Start a conversation with the AI agent.
        
        Args:
            message: User's message/request
            verbose: Whether to show detailed information
            max_iterations: Maximum number of AI iterations
            
        Returns:
            Final response from the AI
        """
        try:
            # Validate inputs
            if not message or not message.strip():
                return "Error: Empty message provided"
            
            if max_iterations <= 0:
                return "Error: max_iterations must be a positive integer"
            
            # Add user message to conversation
            self.messages.append(
                types.Content(role="user", parts=[types.Part(text=message)])
            )
            
            for iteration in range(max_iterations):
                try:
                    response = self.client.models.generate_content(
                        model="gemini-2.0-flash-001",
                        contents=self.messages,
                        config=self.config
                    )
                    
                    if response is None:
                        return "Error: No response received from AI service"
                    
                    if response.usage_metadata is None:
                        return "Error: Malformed response from AI service"
                    
                    if verbose:
                        print(f"Iteration {iteration + 1}:")
                        print(f"  Prompt Tokens: {response.usage_metadata.prompt_token_count}")
                        print(f"  Response Tokens: {response.usage_metadata.candidates_token_count}")
                    
                    # Add AI response to conversation
                    if response.candidates:
                        for candidate in response.candidates:
                            if candidate and candidate.content:
                                self.messages.append(candidate.content)
                    
                    # Handle function calls
                    if response.function_calls:
                        function_responses = []
                        for function_call_part in response.function_calls:
                            try:
                                result = self.execute_function(function_call_part, verbose)
                                function_responses.append(
                                    types.Part(function_response=result.parts[0].function_response)
                                )
                            except Exception as func_error:
                                # Handle function execution errors gracefully
                                error_response = types.Content(
                                    role="tool",
                                    parts=[
                                        types.Part.from_function_response(
                                            name=function_call_part.name,
                                            response={"error": f"Function execution failed: {str(func_error)}"},
                                        )
                                    ],
                                )
                                function_responses.append(
                                    types.Part(function_response=error_response.parts[0].function_response)
                                )
                        
                        self.messages.append(types.Content(
                            role="user",
                            parts=function_responses
                        ))
                    else:
                        # Return final response
                        final_response = response.text or "No response generated"
                        return final_response
                        
                except Exception as iter_error:
                    if verbose:
                        print(f"Iteration {iteration + 1} failed: {str(iter_error)}")
                    
                    # If it's a critical error, return immediately
                    if "authentication" in str(iter_error).lower() or "api_key" in str(iter_error).lower():
                        return f"Authentication Error: {str(iter_error)}"
                    
                    # If it's a rate limit error, suggest retry
                    if "rate limit" in str(iter_error).lower() or "quota" in str(iter_error).lower():
                        return f"Rate Limit Error: {str(iter_error)}. Please try again later."
                    
                    # For other errors, continue to next iteration if possible
                    if iteration == max_iterations - 1:
                        return f"Error: {str(iter_error)}"
                    continue
            
            return f"Maximum iterations ({max_iterations}) reached without final response"
        
        except Exception as e:
            return f"Critical Error: {str(e)}"