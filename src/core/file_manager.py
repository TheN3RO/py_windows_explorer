"""
File system manager for handling file and directory operations.
"""
import os
import stat
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime


class FileSystemItem:
    """Represents a file or directory with its properties."""
    
    def __init__(self, path: Path):
        self.path = path
        self._stat_info = None
        
    @property
    def name(self) -> str:
        """Get the name of the file or directory."""
        return self.path.name
    
    @property
    def is_dir(self) -> bool:
        """Check if the item is a directory."""
        return self.path.is_dir()
    
    @property
    def is_file(self) -> bool:
        """Check if the item is a file."""
        return self.path.is_file()
    
    @property
    def size(self) -> int:
        """Get file size in bytes. Returns 0 for directories."""
        try:
            if self.is_file:
                return self.path.stat().st_size
            return 0
        except (OSError, PermissionError):
            return 0
    
    @property
    def modified_time(self) -> datetime:
        """Get last modification time."""
        try:
            return datetime.fromtimestamp(self.path.stat().st_mtime)
        except (OSError, PermissionError):
            return datetime.min
    
    @property
    def created_time(self) -> datetime:
        """Get creation time."""
        try:
            return datetime.fromtimestamp(self.path.stat().st_ctime)
        except (OSError, PermissionError):
            return datetime.min
    
    @property
    def extension(self) -> str:
        """Get file extension (lowercase, without dot)."""
        return self.path.suffix.lower().lstrip('.')
    
    @property
    def is_hidden(self) -> bool:
        """Check if the file/directory is hidden (Windows)."""
        try:
            attrs = self.path.stat().st_file_attributes
            return bool(attrs & stat.FILE_ATTRIBUTE_HIDDEN)
        except (AttributeError, OSError):
            # Fallback for non-Windows or access errors
            return self.name.startswith('.')
    
    @property
    def is_system(self) -> bool:
        """Check if the file/directory is a system file (Windows)."""
        try:
            attrs = self.path.stat().st_file_attributes
            return bool(attrs & stat.FILE_ATTRIBUTE_SYSTEM)
        except (AttributeError, OSError):
            return False
    
    def get_properties(self) -> Dict[str, Any]:
        """Get all properties as a dictionary."""
        return {
            'name': self.name,
            'path': str(self.path),
            'is_dir': self.is_dir,
            'is_file': self.is_file,
            'size': self.size,
            'modified_time': self.modified_time,
            'created_time': self.created_time,
            'extension': self.extension,
            'is_hidden': self.is_hidden,
            'is_system': self.is_system,
        }


class FileManager:
    """Manages file system operations."""
    
    def __init__(self):
        self.current_path: Optional[Path] = None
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
    
    def get_items(self, path: Optional[Path] = None) -> List[FileSystemItem]:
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
                    
                    # Filter hidden and system files if needed
                    if not self.show_hidden and item.is_hidden:
                        continue
                    if not self.show_system and item.is_system:
                        continue
                    
                    items.append(item)
                except (OSError, PermissionError):
                    # Skip items we can't access
                    continue
        except (OSError, PermissionError):
            return []
        
        return items
    
    def get_directories(self, path: Optional[Path] = None) -> List[FileSystemItem]:
        """Get only directories from the specified path."""
        return [item for item in self.get_items(path) if item.is_dir]
    
    def get_files(self, path: Optional[Path] = None) -> List[FileSystemItem]:
        """Get only files from the specified path."""
        return [item for item in self.get_items(path) if item.is_file]
    
    def get_parent_directory(self) -> Optional[Path]:
        """Get the parent directory of the current path."""
        if self.current_path and self.current_path.parent != self.current_path:
            return self.current_path.parent
        return None
    
    def navigate_up(self) -> bool:
        """Navigate to the parent directory."""
        parent = self.get_parent_directory()
        if parent:
            return self.set_path(parent)
        return False
    
    def get_drives(self) -> List[str]:
        """Get all available drives on Windows."""
        import string
        drives = []
        for letter in string.ascii_uppercase:
            drive = f"{letter}:\\"
            if os.path.exists(drive):
                drives.append(drive)
        return drives
    
    def search_items(self, pattern: str, path: Optional[Path] = None) -> List[FileSystemItem]:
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
