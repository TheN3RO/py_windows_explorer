"""
File system manager for handling file and directory operations.
"""

import os
import stat
import string
from datetime import datetime
from pathlib import Path
from typing import Any


class FileSystemItem:
    """
    Represent a file or directory with derived properties.

    Attributes:
        path: Path to the file system item
        _stat_info: Cached stat information when available
    """

    def __init__(self, path: Path):
        """
        Initialize a file system item wrapper.

        Args:
            path: Path to the file or directory

        Returns:
            None
        """
        self.path = path
        self._stat_info = None

    @property
    def name(self) -> str:
        """
        Get the name of the file or directory.

        Args:
            None

        Returns:
            File or directory name
        """
        return self.path.name

    @property
    def is_dir(self) -> bool:
        """
        Check if the item is a directory.

        Args:
            None

        Returns:
            True if the item is a directory, False otherwise
        """
        return self.path.is_dir()

    @property
    def is_file(self) -> bool:
        """
        Check if the item is a file.

        Args:
            None

        Returns:
            True if the item is a file, False otherwise
        """
        return self.path.is_file()

    @property
    def size(self) -> int:
        """
        Get file size in bytes.

        Args:
            None

        Returns:
            File size in bytes, or 0 for directories or inaccessible items
        """
        try:
            if self.is_file:
                return self.path.stat().st_size
            return 0
        except (OSError, PermissionError):
            return 0

    @property
    def modified_time(self) -> datetime:
        """
        Get the last modification time.

        Args:
            None

        Returns:
            Modification time or datetime.min on error
        """
        try:
            return datetime.fromtimestamp(self.path.stat().st_mtime)
        except (OSError, PermissionError):
            return datetime.min

    @property
    def created_time(self) -> datetime:
        """
        Get the creation time.

        Args:
            None

        Returns:
            Creation time or datetime.min on error
        """
        try:
            return datetime.fromtimestamp(self.path.stat().st_ctime)
        except (OSError, PermissionError):
            return datetime.min

    @property
    def extension(self) -> str:
        """
        Get the file extension in lowercase without the dot.

        Args:
            None

        Returns:
            File extension string
        """
        return self.path.suffix.lower().lstrip(".")

    @property
    def is_hidden(self) -> bool:
        """
        Check if the file or directory is hidden.

        Args:
            None

        Returns:
            True if hidden, False otherwise
        """
        try:
            attrs = self.path.stat().st_file_attributes
            return bool(attrs & stat.FILE_ATTRIBUTE_HIDDEN)
        except (AttributeError, OSError):
            return self.name.startswith(".")

    @property
    def is_system(self) -> bool:
        """
        Check if the file or directory is a system item.

        Args:
            None

        Returns:
            True if system item, False otherwise
        """
        try:
            attrs = self.path.stat().st_file_attributes
            return bool(attrs & stat.FILE_ATTRIBUTE_SYSTEM)
        except (AttributeError, OSError):
            return False

    def get_properties(self) -> dict[str, Any]:
        """
        Get all properties as a dictionary.

        Args:
            None

        Returns:
            Mapping of property names to values
        """
        return {
            "name": self.name,
            "path": str(self.path),
            "is_dir": self.is_dir,
            "is_file": self.is_file,
            "size": self.size,
            "modified_time": self.modified_time,
            "created_time": self.created_time,
            "extension": self.extension,
            "is_hidden": self.is_hidden,
            "is_system": self.is_system,
        }


class FileManager:
    """
    Manage file system operations.

    Attributes:
        current_path: Current directory path
        show_hidden: Whether to include hidden files
        show_system: Whether to include system files
    """

    def __init__(self):
        """
        Initialize the file manager.

        Args:
            None

        Returns:
            None
        """
        self.current_path: Path | None = None
        self.show_hidden = False
        self.show_system = False

    def set_path(self, path: str | Path) -> bool:
        """
        Set the current directory path.

        Args:
            path: Directory path to navigate to

        Returns:
            True if successful, False otherwise
        """
        try:
            path_obj = Path(path).resolve()
            if path_obj.exists() and path_obj.is_dir():
                self.current_path = path_obj
                return True
            return False
        except (OSError, PermissionError):
            return False

    def get_items(self, path: Path | None = None) -> list[FileSystemItem]:
        """
        Get all items in the specified directory.

        Args:
            path: Directory path. If None, uses current_path

        Returns:
            List of FileSystemItem objects
        """
        target_path = path or self.current_path
        if not target_path:
            return []

        items = []
        try:
            for entry in target_path.iterdir():
                try:
                    item = FileSystemItem(entry)

                    if not self.show_hidden and item.is_hidden:
                        continue
                    if not self.show_system and item.is_system:
                        continue

                    items.append(item)
                except (OSError, PermissionError):
                    continue
        except (OSError, PermissionError):
            return []

        return items

    def get_directories(self, path: Path | None = None) -> list[FileSystemItem]:
        """
        Get only directories from the specified path.

        Args:
            path: Directory path. If None, uses current_path

        Returns:
            List of directory items
        """
        return [item for item in self.get_items(path) if item.is_dir]

    def get_files(self, path: Path | None = None) -> list[FileSystemItem]:
        """
        Get only files from the specified path.

        Args:
            path: Directory path. If None, uses current_path

        Returns:
            List of file items
        """
        return [item for item in self.get_items(path) if item.is_file]

    def get_parent_directory(self) -> Path | None:
        """
        Get the parent directory of the current path.

        Args:
            None

        Returns:
            Parent path or None if not available
        """
        if self.current_path and self.current_path.parent != self.current_path:
            return self.current_path.parent
        return None

    def navigate_up(self) -> bool:
        """
        Navigate to the parent directory.

        Args:
            None

        Returns:
            True if navigation succeeded, False otherwise
        """
        parent = self.get_parent_directory()
        if parent:
            return self.set_path(parent)
        return False

    def get_drives(self) -> list[str]:
        """
        Get all available drives on Windows.

        Args:
            None

        Returns:
            List of drive root paths
        """
        drives = []
        for letter in string.ascii_uppercase:
            drive = f"{letter}:\\"
            if os.path.exists(drive):
                drives.append(drive)
        return drives

    def search_items(self, pattern: str, path: Path | None = None) -> list[FileSystemItem]:
        """
        Search for items matching a pattern in the specified directory.

        Args:
            pattern: Search pattern (supports wildcards)
            path: Directory to search in

        Returns:
            List of matching FileSystemItem objects
        """
        target_path = path or self.current_path
        if not target_path:
            return []

        items = []
        try:
            for entry in target_path.glob(pattern):
                try:
                    item = FileSystemItem(entry)
                    items.append(item)
                except (OSError, PermissionError):
                    continue
        except (OSError, PermissionError):
            return []

        return items
