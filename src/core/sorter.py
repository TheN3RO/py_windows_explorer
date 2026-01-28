"""
Sorting and grouping functionality for file system items.
"""

from collections.abc import Callable
from datetime import datetime, timedelta
from enum import Enum

from src.core.file_manager import FileSystemItem


class SortCriteria(Enum):
    """
    Available sorting criteria.

    Attributes:
        NAME: Sort by name
        SIZE: Sort by size
        MODIFIED_DATE: Sort by modified date
        CREATED_DATE: Sort by created date
        EXTENSION: Sort by extension
        TYPE: Sort by type
    """

    NAME = "name"
    SIZE = "size"
    MODIFIED_DATE = "modified_date"
    CREATED_DATE = "created_date"
    EXTENSION = "extension"
    TYPE = "type"


class SortOrder(Enum):
    """
    Sort order direction.

    Attributes:
        ASCENDING: Sort ascending
        DESCENDING: Sort descending
    """

    ASCENDING = "asc"
    DESCENDING = "desc"


class GroupCriteria(Enum):
    """
    Available grouping criteria.

    Attributes:
        NONE: No grouping
        TYPE: Group by type
        EXTENSION: Group by extension
        MODIFIED_DATE: Group by modified date
        SIZE: Group by size
    """

    NONE = "none"
    TYPE = "type"
    EXTENSION = "extension"
    MODIFIED_DATE = "modified_date"
    SIZE = "size"


class FileSorter:
    """
    Handle sorting and grouping of file system items.

    Attributes:
        None
    """

    @staticmethod
    def sort_items(
        items: list[FileSystemItem],
        criteria: SortCriteria = SortCriteria.NAME,
        order: SortOrder = SortOrder.ASCENDING,
        folders_first: bool = True,
    ) -> list[FileSystemItem]:
        """
        Sort file system items based on criteria.

        Args:
            items: List of items to sort
            criteria: Sorting criteria
            order: Sort order (ascending/descending)
            folders_first: If True, directories appear before files

        Returns:
            Sorted list of items
        """
        reverse = order == SortOrder.DESCENDING

        sort_functions: dict[SortCriteria, Callable] = {
            SortCriteria.NAME: lambda x: x.name.lower(),
            SortCriteria.SIZE: lambda x: x.size,
            SortCriteria.MODIFIED_DATE: lambda x: x.modified_time,
            SortCriteria.CREATED_DATE: lambda x: x.created_time,
            SortCriteria.EXTENSION: lambda x: x.extension.lower(),
            SortCriteria.TYPE: lambda x: ("folder" if x.is_dir else x.extension.lower()),
        }

        key_func = sort_functions.get(criteria, lambda x: x.name.lower())

        if folders_first:
            dirs = sorted([item for item in items if item.is_dir], key=key_func, reverse=reverse)
            files = sorted([item for item in items if item.is_file], key=key_func, reverse=reverse)
            return dirs + files
        return sorted(items, key=key_func, reverse=reverse)

    @staticmethod
    def group_items(
        items: list[FileSystemItem], criteria: GroupCriteria = GroupCriteria.NONE
    ) -> dict[str, list[FileSystemItem]]:
        """
        Group file system items based on criteria.

        Args:
            items: List of items to group
            criteria: Grouping criteria

        Returns:
            Dictionary mapping group names to lists of items
        """
        if criteria == GroupCriteria.NONE:
            return {"All Items": items}

        groups: dict[str, list[FileSystemItem]] = {}

        if criteria == GroupCriteria.TYPE:
            for item in items:
                group_name = "Folders" if item.is_dir else "Files"
                groups.setdefault(group_name, []).append(item)

        elif criteria == GroupCriteria.EXTENSION:
            for item in items:
                if item.is_dir:
                    group_name = "Folders"
                elif item.extension:
                    group_name = f".{item.extension.upper()} files"
                else:
                    group_name = "No extension"
                groups.setdefault(group_name, []).append(item)

        elif criteria == GroupCriteria.MODIFIED_DATE:
            now = datetime.now()
            today = now.date()

            for item in items:
                mod_date = item.modified_time.date()
                if mod_date == today:
                    group_name = "Today"
                elif mod_date == (today - timedelta(days=1)):
                    group_name = "Yesterday"
                elif mod_date >= (today - timedelta(days=7)):
                    group_name = "Last 7 days"
                elif mod_date >= (today - timedelta(days=30)):
                    group_name = "Last 30 days"
                elif mod_date.year == today.year:
                    group_name = "Earlier this year"
                else:
                    group_name = f"Year {mod_date.year}"
                groups.setdefault(group_name, []).append(item)

        elif criteria == GroupCriteria.SIZE:
            for item in items:
                if item.is_dir:
                    group_name = "Folders"
                else:
                    size = item.size
                    if size == 0:
                        group_name = "Empty"
                    elif size < 1024:
                        group_name = "Tiny (< 1 KB)"
                    elif size < 1024 * 1024:
                        group_name = "Small (< 1 MB)"
                    elif size < 10 * 1024 * 1024:
                        group_name = "Medium (< 10 MB)"
                    elif size < 100 * 1024 * 1024:
                        group_name = "Large (< 100 MB)"
                    else:
                        group_name = "Very Large (≥ 100 MB)"
                groups.setdefault(group_name, []).append(item)

        return groups


class FileFilter:
    """
    Filter file system items based on various criteria.

    Attributes:
        None
    """

    @staticmethod
    def filter_by_extension(
        items: list[FileSystemItem], extensions: list[str]
    ) -> list[FileSystemItem]:
        """
        Filter items by file extensions.

        Args:
            items: Items to filter
            extensions: Extension list to include

        Returns:
            Filtered list of items
        """
        extensions_lower = [ext.lower().lstrip(".") for ext in extensions]
        return [item for item in items if item.is_dir or item.extension in extensions_lower]

    @staticmethod
    def filter_by_name(items: list[FileSystemItem], pattern: str) -> list[FileSystemItem]:
        """
        Filter items by name pattern (case-insensitive).

        Args:
            items: Items to filter
            pattern: Substring pattern to match

        Returns:
            Filtered list of items
        """
        pattern_lower = pattern.lower()
        return [item for item in items if pattern_lower in item.name.lower()]

    @staticmethod
    def filter_by_size(
        items: list[FileSystemItem], min_size: int = 0, max_size: int = float("inf")
    ) -> list[FileSystemItem]:
        """
        Filter items by size range in bytes.

        Args:
            items: Items to filter
            min_size: Minimum size in bytes
            max_size: Maximum size in bytes

        Returns:
            Filtered list of items
        """
        return [item for item in items if item.is_dir or (min_size <= item.size <= max_size)]
