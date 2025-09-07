"""
Tests for file operations tool
"""
import os
import tempfile
import shutil
import pytest

from src.tools.file_operations import FileOperations


class TestFileOperations:
    """Test class for FileOperations tool."""
    
    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.temp_dir = tempfile.mkdtemp()
        self.file_ops = FileOperations(self.temp_dir)
        
        # Create test files
        self.test_file = os.path.join(self.temp_dir, "test.py")
        with open(self.test_file, 'w') as f:
            f.write("# Test file\nimport os\nprint('Hello World')\n")
        
        self.test_dir = os.path.join(self.temp_dir, "subdir")
        os.makedirs(self.test_dir)
        
        self.test_file2 = os.path.join(self.test_dir, "test2.py")
        with open(self.test_file2, 'w') as f:
            f.write("# Another test file\ndef test_function():\n    return True\n")
    
    def teardown_method(self):
        """Clean up after each test method."""
        shutil.rmtree(self.temp_dir)
    
    def test_list_files_current_directory(self):
        """Test listing files in current directory."""
        result = self.file_ops.list_files(".")
        assert "test.py" in result
        assert "subdir" in result
        assert "Contents of ." in result
    
    def test_list_files_subdirectory(self):
        """Test listing files in subdirectory."""
        result = self.file_ops.list_files("subdir")
        assert "test2.py" in result
        assert "Contents of subdir" in result
    
    def test_list_files_nonexistent_directory(self):
        """Test listing files in non-existent directory."""
        result = self.file_ops.list_files("nonexistent")
        assert "Error: Directory" in result
        assert "does not exist" in result
    
    def test_read_file_success(self):
        """Test reading a file successfully."""
        result = self.file_ops.read_file("test.py")
        assert "# Test file" in result
        assert "import os" in result
        assert "Hello World" in result
    
    def test_read_file_nonexistent(self):
        """Test reading non-existent file."""
        result = self.file_ops.read_file("nonexistent.py")
        assert "Error: File" in result
        assert "does not exist" in result
    
    def test_read_file_outside_working_dir(self):
        """Test reading file outside working directory."""
        result = self.file_ops.read_file("../outside.py")
        assert "Error:" in result
        assert "outside the working directory" in result
    
    def test_write_file_success(self):
        """Test writing a file successfully."""
        content = "# New test file\nprint('New content')\n"
        result = self.file_ops.write_file("new_file.py", content)
        assert "Successfully wrote" in result
        
        # Verify file was created
        new_file_path = os.path.join(self.temp_dir, "new_file.py")
        assert os.path.exists(new_file_path)
        
        with open(new_file_path, 'r') as f:
            assert f.read() == content
    
    def test_write_file_create_directories(self):
        """Test writing file with directory creation."""
        content = "# File in new directory\n"
        result = self.file_ops.write_file("newdir/newfile.py", content, create_dirs=True)
        assert "Successfully wrote" in result
        
        # Verify file and directory were created
        new_file_path = os.path.join(self.temp_dir, "newdir", "newfile.py")
        assert os.path.exists(new_file_path)
    
    def test_write_file_outside_working_dir(self):
        """Test writing file outside working directory."""
        result = self.file_ops.write_file("../outside.py", "content")
        assert "Error:" in result
        assert "outside the working directory" in result
    
    def test_search_in_files_success(self):
        """Test searching for pattern in files."""
        result = self.file_ops.search_in_files("import")
        assert "test.py:2: import os" in result
        assert "Found" in result
        assert "matches" in result
    
    def test_search_in_files_with_extension(self):
        """Test searching with file extension filter."""
        result = self.file_ops.search_in_files("def", ".py")
        assert "test2.py" in result
        assert "def test_function" in result
    
    def test_search_in_files_no_results(self):
        """Test searching with no matching results."""
        result = self.file_ops.search_in_files("nonexistent_pattern")
        assert "No matches found" in result
    
    def test_create_directory_success(self):
        """Test creating a new directory."""
        result = self.file_ops.create_directory("new_directory")
        assert "Successfully created directory" in result
        
        # Verify directory was created
        new_dir_path = os.path.join(self.temp_dir, "new_directory")
        assert os.path.exists(new_dir_path)
        assert os.path.isdir(new_dir_path)
    
    def test_create_directory_already_exists(self):
        """Test creating directory that already exists."""
        result = self.file_ops.create_directory("subdir")
        assert "Error: Directory" in result
        assert "already exists" in result
    
    def test_create_directory_outside_working_dir(self):
        """Test creating directory outside working directory."""
        result = self.file_ops.create_directory("../outside_dir")
        assert "Error:" in result
        assert "outside the working directory" in result
    
    def test_get_file_info_file(self):
        """Test getting information about a file."""
        result = self.file_ops.get_file_info("test.py")
        assert "Information for test.py" in result
        assert "Type: File" in result
        assert "Size:" in result
        assert "Modified:" in result
        assert "Lines:" in result  # Python file should show line count
    
    def test_get_file_info_directory(self):
        """Test getting information about a directory."""
        result = self.file_ops.get_file_info("subdir")
        assert "Information for subdir" in result
        assert "Type: Directory" in result
        assert "Size:" in result
    
    def test_get_file_info_nonexistent(self):
        """Test getting info for non-existent file."""
        result = self.file_ops.get_file_info("nonexistent.py")
        assert "Error:" in result
        assert "does not exist" in result
    
    def test_execute_valid_function(self):
        """Test executing valid function through execute method."""
        result = self.file_ops.execute("list_files", directory=".")
        assert "test.py" in result
    
    def test_execute_invalid_function(self):
        """Test executing invalid function through execute method."""
        result = self.file_ops.execute("invalid_function")
        assert "Unknown function" in result