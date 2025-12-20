"""
Basic tests for file manager functionality.
"""
import pytest
from pathlib import Path
from src.core.file_manager import FileManager, FileSystemItem


def test_file_system_item_properties(tmp_path):
    """Test FileSystemItem properties."""
    # Create a test file
    test_file = tmp_path / "test.txt"
    test_file.write_text("Hello World")
    
    item = FileSystemItem(test_file)
    
    assert item.name == "test.txt"
    assert item.is_file == True
    assert item.is_dir == False
    assert item.extension == "txt"
    assert item.size > 0


def test_file_manager_set_path(tmp_path):
    """Test setting path in FileManager."""
    manager = FileManager()
    
    # Test valid path
    assert manager.set_path(tmp_path) == True
    assert manager.current_path == tmp_path
    
    # Test invalid path
    invalid_path = tmp_path / "nonexistent"
    assert manager.set_path(invalid_path) == False


def test_file_manager_get_items(tmp_path):
    """Test getting items from directory."""
    # Create test files and directories
    (tmp_path / "file1.txt").write_text("test")
    (tmp_path / "file2.py").write_text("test")
    (tmp_path / "subdir").mkdir()
    
    manager = FileManager()
    manager.set_path(tmp_path)
    
    items = manager.get_items()
    assert len(items) == 3
    
    # Check that we have both files and directories
    file_names = [item.name for item in items]
    assert "file1.txt" in file_names
    assert "file2.py" in file_names
    assert "subdir" in file_names


def test_file_manager_filter_by_type(tmp_path):
    """Test filtering files and directories."""
    # Create test items
    (tmp_path / "file.txt").write_text("test")
    (tmp_path / "dir").mkdir()
    
    manager = FileManager()
    manager.set_path(tmp_path)
    
    files = manager.get_files()
    dirs = manager.get_directories()
    
    assert len(files) == 1
    assert len(dirs) == 1
    assert files[0].is_file == True
    assert dirs[0].is_dir == True


if __name__ == "__main__":
    pytest.main([__file__])
