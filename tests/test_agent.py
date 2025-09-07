"""
Tests for the main CodeAgent class
"""
import os
import tempfile
import shutil
from unittest.mock import Mock, patch

from src.agent import CodeAgent


class TestCodeAgent:
    """Test class for CodeAgent."""
    
    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create a test file
        self.test_file = os.path.join(self.temp_dir, "test.py")
        with open(self.test_file, 'w') as f:
            f.write("# Test file\nprint('Hello World')\n")
    
    def teardown_method(self):
        """Clean up after each test method."""
        shutil.rmtree(self.temp_dir)
    
    def test_agent_initialization_with_api_key(self):
        """Test agent initialization with API key."""
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            agent = CodeAgent(working_dir=self.temp_dir)
            assert agent.working_dir == self.temp_dir
            assert agent.api_key == 'test_key'
    
    def test_agent_tools_initialization(self):
        """Test that all tools are properly initialized."""
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            agent = CodeAgent(working_dir=self.temp_dir)
            
            # Check that all tools are initialized
            assert hasattr(agent, 'file_ops')
            assert hasattr(agent, 'shell_exec')
            assert hasattr(agent, 'code_analyzer')
            assert hasattr(agent, 'project_detector')
            assert hasattr(agent, 'code_generator')
    
    def test_execute_function_file_operations(self):
        """Test executing file operation functions."""
        with patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'}):
            agent = CodeAgent(working_dir=self.temp_dir)
            
            # Mock function call part
            mock_function_call = Mock()
            mock_function_call.name = "list_files"
            mock_function_call.args = {"directory": "."}
            
            result = agent.execute_function(mock_function_call)
            
            assert result.role == "tool"
            assert len(result.parts) == 1
            # The result should contain file listing
            response_data = result.parts[0].function_response.response
            assert "result" in response_data
            assert "test.py" in response_data["result"]