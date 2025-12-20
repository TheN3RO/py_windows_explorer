"""
Tests for sorting functionality.
"""
import pytest
from pathlib import Path
from src.core.file_manager import FileSystemItem
from src.core.sorter import FileSorter, SortCriteria, SortOrder, GroupCriteria


def create_test_item(tmp_path, name, is_dir=False):
    """Helper to create test items."""
    path = tmp_path / name
    if is_dir:
        path.mkdir(exist_ok=True)
    else:
        path.write_text("test")
    return FileSystemItem(path)


def test_sort_by_name(tmp_path):
    """Test sorting by name."""
    items = [
        create_test_item(tmp_path, "zebra.txt"),
        create_test_item(tmp_path, "apple.txt"),
        create_test_item(tmp_path, "banana.txt"),
    ]
    
    sorted_items = FileSorter.sort_items(items, SortCriteria.NAME, SortOrder.ASCENDING)
    names = [item.name for item in sorted_items]
    
    assert names == ["apple.txt", "banana.txt", "zebra.txt"]


def test_folders_first(tmp_path):
    """Test folders appearing before files."""
    items = [
        create_test_item(tmp_path, "file.txt", is_dir=False),
        create_test_item(tmp_path, "folder", is_dir=True),
    ]
    
    sorted_items = FileSorter.sort_items(
        items,
        SortCriteria.NAME,
        SortOrder.ASCENDING,
        folders_first=True
    )
    
    assert sorted_items[0].is_dir == True
    assert sorted_items[1].is_file == True


def test_group_by_type(tmp_path):
    """Test grouping by type."""
    items = [
        create_test_item(tmp_path, "file.txt"),
        create_test_item(tmp_path, "folder", is_dir=True),
    ]
    
    groups = FileSorter.group_items(items, GroupCriteria.TYPE)
    
    assert "Folders" in groups
    assert "Files" in groups
    assert len(groups["Folders"]) == 1
    assert len(groups["Files"]) == 1


if __name__ == "__main__":
    pytest.main([__file__])
