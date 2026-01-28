"""
Unit tests for FileManager and FileSystemItem classes.
"""
import pytest
from pathlib import Path
from src.core.file_manager import FileManager, FileSystemItem


class TestFileSystemItem:
    """
    Test FileSystemItem class functionality.

    Attributes:
        None
    """

    def test_creation_with_file(self, sample_files):
        """
        Test FileSystemItem creation with a file.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        item = FileSystemItem(sample_files["txt_file"])
        assert item.path == sample_files["txt_file"]
        assert item.name == "test.txt"
        assert item.is_file
        assert not item.is_dir

    def test_creation_with_directory(self, sample_files):
        """
        Test FileSystemItem creation with a directory.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        item = FileSystemItem(sample_files["subdir"])
        assert item.path == sample_files["subdir"]
        assert item.name == "subdir"
        assert item.is_dir
        assert not item.is_file

    def test_file_size(self, sample_files):
        """
        Test file size property.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        item = FileSystemItem(sample_files["txt_file"])
        assert item.size > 0

    def test_directory_size_returns_zero(self, sample_files):
        """
        Test that directory size returns 0.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        item = FileSystemItem(sample_files["subdir"])
        assert item.size == 0

    def test_extension_property(self, sample_files):
        """
        Test file extension property.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        txt_item = FileSystemItem(sample_files["txt_file"])
        assert txt_item.extension == "txt"
        
        py_item = FileSystemItem(sample_files["py_file"])
        assert py_item.extension == "py"

    def test_modified_time(self, sample_files):
        """
        Test modified time property.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        item = FileSystemItem(sample_files["txt_file"])
        assert item.modified_time is not None

    def test_created_time(self, sample_files):
        """
        Test created time property.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        item = FileSystemItem(sample_files["txt_file"])
        assert item.created_time is not None

    def test_get_properties(self, sample_files):
        """
        Test get_properties returns all properties.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        item = FileSystemItem(sample_files["txt_file"])
        props = item.get_properties()
        
        assert "name" in props
        assert "path" in props
        assert "size" in props
        assert "extension" in props
        assert props["name"] == "test.txt"


class TestFileManager:
    """
    Test FileManager class functionality.

    Attributes:
        None
    """

    def test_initialization(self, file_manager_instance):
        """
        Test FileManager initialization.

        Args:
            file_manager_instance: FileManager fixture

        Returns:
            None
        """
        fm = file_manager_instance
        assert fm.current_path is None
        assert not fm.show_hidden
        assert not fm.show_system

    def test_set_path_success(self, file_manager_instance, sample_files):
        """
        Test setting a valid path.

        Args:
            file_manager_instance: FileManager fixture
            sample_files: Sample files fixture

        Returns:
            None
        """
        fm = file_manager_instance
        result = fm.set_path(sample_files["root"])
        assert result
        assert fm.current_path == sample_files["root"]

    def test_set_path_invalid(self, file_manager_instance):
        """
        Test setting an invalid path.

        Args:
            file_manager_instance: FileManager fixture

        Returns:
            None
        """
        fm = file_manager_instance
        result = fm.set_path("/nonexistent/path")
        assert not result

    def test_get_items(self, file_manager_instance, sample_files):
        """
        Test getting items from a directory.

        Args:
            file_manager_instance: FileManager fixture
            sample_files: Sample files fixture

        Returns:
            None
        """
        fm = file_manager_instance
        fm.set_path(sample_files["root"])
        items = fm.get_items()
        
        assert len(items) >= 3
        names = [item.name for item in items]
        assert "test.txt" in names
        assert "test.py" in names
        assert "subdir" in names

    def test_get_directories(self, file_manager_instance, sample_files):
        """
        Test getting only directories.

        Args:
            file_manager_instance: FileManager fixture
            sample_files: Sample files fixture

        Returns:
            None
        """
        fm = file_manager_instance
        fm.set_path(sample_files["root"])
        dirs = fm.get_directories()
        
        assert len(dirs) >= 1
        assert all(item.is_dir for item in dirs)

    def test_get_files(self, file_manager_instance, sample_files):
        """
        Test getting only files.

        Args:
            file_manager_instance: FileManager fixture
            sample_files: Sample files fixture

        Returns:
            None
        """
        fm = file_manager_instance
        fm.set_path(sample_files["root"])
        files = fm.get_files()
        
        assert len(files) >= 3
        assert all(item.is_file for item in files)

    def test_navigate_up(self, file_manager_instance, sample_files):
        """
        Test navigating to parent directory.

        Args:
            file_manager_instance: FileManager fixture
            sample_files: Sample files fixture

        Returns:
            None
        """
        fm = file_manager_instance
        fm.set_path(sample_files["subdir"])
        parent_path = fm.current_path
        
        result = fm.navigate_up()
        assert result
        assert fm.current_path == parent_path.parent

    def test_search_items(self, file_manager_instance, sample_files):
        """
        Test searching for items by pattern.

        Args:
            file_manager_instance: FileManager fixture
            sample_files: Sample files fixture

        Returns:
            None
        """
        fm = file_manager_instance
        fm.set_path(sample_files["root"])
        results = fm.search_items("*.txt")
        
        assert len(results) >= 1
        assert all(item.extension == "txt" for item in results)

    def test_get_parent_directory(self, file_manager_instance, sample_files):
        """
        Test getting parent directory.

        Args:
            file_manager_instance: FileManager fixture
            sample_files: Sample files fixture

        Returns:
            None
        """
        fm = file_manager_instance
        fm.set_path(sample_files["subdir"])
        parent = fm.get_parent_directory()
        
        assert parent is not None
        assert parent == sample_files["root"]

    def test_show_hidden_files_toggle(self, file_manager_instance):
        """
        Test toggling hidden files visibility.

        Args:
            file_manager_instance: FileManager fixture

        Returns:
            None
        """
        fm = file_manager_instance
        assert not fm.show_hidden
        
        fm.show_hidden = True
        assert fm.show_hidden

    def test_show_system_files_toggle(self, file_manager_instance):
        """
        Test toggling system files visibility.

        Args:
            file_manager_instance: FileManager fixture

        Returns:
            None
        """
        fm = file_manager_instance
        assert not fm.show_system
        
        fm.show_system = True
        assert fm.show_system
