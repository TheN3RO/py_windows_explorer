"""
Unit tests for FileSorter and FileFilter classes.
"""
import pytest
from src.core.sorter import FileSorter, SortCriteria, SortOrder, GroupCriteria, FileFilter
from src.core.file_manager import FileSystemItem


class TestFileSorter:
    """
    Test FileSorter class functionality.

    Attributes:
        None
    """

    def test_sort_by_name_ascending(self, sample_files):
        """
        Test sorting items by name in ascending order.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["py_file"]),
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["json_file"]),
        ]
        
        sorted_items = FileSorter.sort_items(items, SortCriteria.NAME, SortOrder.ASCENDING)
        names = [item.name for item in sorted_items]
        
        assert names == sorted(names)

    def test_sort_by_name_descending(self, sample_files):
        """
        Test sorting items by name in descending order.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["py_file"]),
            FileSystemItem(sample_files["txt_file"]),
        ]
        
        sorted_items = FileSorter.sort_items(
            items,
            SortCriteria.NAME,
            SortOrder.DESCENDING
        )
        names = [item.name for item in sorted_items]
        
        assert names == sorted(names, reverse=True)

    def test_sort_by_size(self, sample_files):
        """
        Test sorting items by size.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["py_file"]),
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["json_file"]),
        ]
        
        sorted_items = FileSorter.sort_items(items, SortCriteria.SIZE)
        sizes = [item.size for item in sorted_items]
        
        assert sizes == sorted(sizes)

    def test_sort_by_extension(self, sample_files):
        """
        Test sorting items by extension.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["py_file"]),
            FileSystemItem(sample_files["json_file"]),
        ]
        
        sorted_items = FileSorter.sort_items(items, SortCriteria.EXTENSION)
        extensions = [item.extension for item in sorted_items]
        
        assert extensions == sorted(extensions)

    def test_folders_first(self, sample_files):
        """
        Test sorting with folders first.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["subdir"]),
            FileSystemItem(sample_files["py_file"]),
        ]
        
        sorted_items = FileSorter.sort_items(items, folders_first=True)
        
        assert sorted_items[0].is_dir
        assert all(item.is_file for item in sorted_items[1:])

    def test_folders_not_first(self, sample_files):
        """
        Test sorting without folders first.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["subdir"]),
            FileSystemItem(sample_files["py_file"]),
        ]
        
        sorted_items = FileSorter.sort_items(items, folders_first=False)
        names = [item.name for item in sorted_items]
        assert names == sorted(names)

    def test_group_by_type(self, sample_files):
        """
        Test grouping items by type.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["subdir"]),
            FileSystemItem(sample_files["py_file"]),
        ]
        
        groups = FileSorter.group_items(items, GroupCriteria.TYPE)
        
        assert "Folders" in groups
        assert "Files" in groups
        assert len(groups["Folders"]) >= 1
        assert len(groups["Files"]) >= 2

    def test_group_by_extension(self, sample_files):
        """
        Test grouping items by extension.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["py_file"]),
            FileSystemItem(sample_files["json_file"]),
        ]
        
        groups = FileSorter.group_items(items, GroupCriteria.EXTENSION)
        
        assert ".TXT files" in groups
        assert ".PY files" in groups
        assert ".JSON files" in groups

    def test_group_by_none(self, sample_files):
        """
        Test no grouping.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["py_file"]),
        ]
        
        groups = FileSorter.group_items(items, GroupCriteria.NONE)
        
        assert "All Items" in groups
        assert len(groups) == 1


class TestFileFilter:
    """
    Test FileFilter class functionality.

    Attributes:
        None
    """

    def test_filter_by_extension(self, sample_files):
        """
        Test filtering items by extension.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["py_file"]),
            FileSystemItem(sample_files["json_file"]),
        ]
        
        filtered = FileFilter.filter_by_extension(items, [".txt", ".py"])
        
        assert len(filtered) == 2
        extensions = [item.extension for item in filtered]
        assert "txt" in extensions
        assert "py" in extensions
        assert "json" not in extensions

    def test_filter_by_name(self, sample_files):
        """
        Test filtering items by name pattern.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["py_file"]),
            FileSystemItem(sample_files["json_file"]),
        ]
        
        filtered = FileFilter.filter_by_name(items, "test")
        assert len(filtered) == 3
        
        filtered = FileFilter.filter_by_name(items, ".py")
        assert len(filtered) == 1
        assert filtered[0].extension == "py"

    def test_filter_by_size(self, sample_files):
        """
        Test filtering items by size range.

        Args:
            sample_files: Sample files fixture

        Returns:
            None
        """
        items = [
            FileSystemItem(sample_files["txt_file"]),
            FileSystemItem(sample_files["py_file"]),
        ]
        
        filtered = FileFilter.filter_by_size(items, min_size=5)
        assert len(filtered) >= 1
        assert all(item.size >= 5 for item in filtered)
