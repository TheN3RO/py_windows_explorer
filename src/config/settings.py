"""
Application settings and configuration management.
"""

import json
import os
import sys
import winreg
from copy import deepcopy
from pathlib import Path
from typing import Any


class Settings:
    """
    Manage application settings and user preferences.

    Loads settings from disk, provides typed accessors, and persists updates
    to a JSON configuration file in the user's local AppData directory.

    Attributes:
        config_path: Path to the configuration JSON file
        settings: In-memory settings dictionary
    """

    DEFAULT_SETTINGS = {
        "editors": {},
        "editor_associations": {},
        "auto_select_editor": True,
        "run_at_startup": False,
        "show_hidden_files": False,
        "show_system_files": False,
        "sort_criteria": "name",
        "sort_order": "asc",
        "folders_first": True,
        "group_criteria": "none",
        "preview_pane_visible": True,
        "preview_max_size_mb": 1.0,
        "preview_show_line_numbers": True,
        "preview_enabled_types": {"text_code": True, "images": True, "documents": True},
        "preview_disabled_extensions": [],
        "show_tray_notification": True,
        "window_geometry": {"width": 1200, "height": 800, "x": 100, "y": 100},
        "last_path_left": "",
        "last_path_right": "",
        "theme": "system",
        "recent_folders": [],
        "favorite_folders": [],
        "shortcuts": {
            "back": "Alt+Left",
            "forward": "Alt+Right",
            "switch_pane_right": "Ctrl+Right",
            "switch_pane_left": "Ctrl+Left",
            "cut": "Ctrl+X",
            "copy": "Ctrl+C",
            "paste": "Ctrl+V",
            "delete": "Delete",
            "rename": "F2",
            "new": "Ctrl+N",
            "refresh": "F5",
            "open_location": "Ctrl+O",
            "settings": "Ctrl+,",
            "exit": "Ctrl+Q",
        },
    }

    def __init__(self, config_path: Path | None = None):
        """
        Initialize the settings manager and load persisted values.

        Args:
            config_path: Path to config file. If None, uses default location

        Returns:
            None
        """
        if config_path is None:
            appdata = Path(os.environ.get("LOCALAPPDATA", "~")).expanduser()
            config_dir = appdata / "PyWindowsExplorer"
            config_dir.mkdir(parents=True, exist_ok=True)
            config_path = config_dir / "config.json"

        self.config_path = config_path
        self.settings = deepcopy(self.DEFAULT_SETTINGS)
        self.load()

    def load(self) -> bool:
        """
        Load settings from disk and merge with defaults.

        Args:
            None

        Returns:
            True if successful, False otherwise
        """
        try:
            if self.config_path.exists():
                with open(self.config_path, encoding="utf-8") as f:
                    loaded_settings = json.load(f)
                    self.settings = {**self.DEFAULT_SETTINGS, **loaded_settings}
                return True
            return False
        except (OSError, json.JSONDecodeError):
            return False

    def save(self) -> bool:
        """
        Persist current settings to disk.

        Args:
            None

        Returns:
            True if successful, False otherwise
        """
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2)
            return True
        except OSError:
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """
        Retrieve a setting value by key.

        Args:
            key: Setting key
            default: Default value if key is missing

        Returns:
            Stored setting value or default
        """
        return self.settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """
        Set a setting value by key.

        Args:
            key: Setting key
            value: Value to store

        Returns:
            None
        """
        self.settings[key] = value

    def add_editor(self, name: str, executable_path: str, extensions: list[str] = None) -> None:
        """
        Add a custom editor and optional file associations.

        Args:
            name: Editor name
            executable_path: Path to the editor executable
            extensions: List of file extensions this editor handles (e.g., ['.py', '.txt'])

        Returns:
            None
        """
        editors = self.settings.get("editors", {})
        editors[name] = executable_path
        self.settings["editors"] = editors

        if extensions:
            associations = self.settings.get("editor_associations", {})
            associations[name] = [ext.lower() for ext in extensions]
            self.settings["editor_associations"] = associations

    def remove_editor(self, name: str) -> bool:
        """
        Remove a custom editor and its associations.

        Args:
            name: Editor name to remove

        Returns:
            True if removed, False if not found
        """
        editors = self.settings.get("editors", {})
        if name in editors:
            del editors[name]
            self.settings["editors"] = editors

            associations = self.settings.get("editor_associations", {})
            if name in associations:
                del associations[name]
                self.settings["editor_associations"] = associations
            return True
        return False

    def get_editors(self) -> dict[str, str]:
        """
        Get all registered editors.

        Args:
            None

        Returns:
            Mapping of editor names to executable paths
        """
        return self.settings.get("editors", {})

    def get_editor_associations(self) -> dict[str, list[str]]:
        """
        Get editor file extension associations.

        Args:
            None

        Returns:
            Mapping of editor names to extension lists
        """
        return self.settings.get("editor_associations", {})

    def update_editor_extensions(self, editor_name: str, extensions: list[str]) -> bool:
        """
        Update file extensions for an editor.

        Args:
            editor_name: Editor name to update
            extensions: List of file extensions to associate

        Returns:
            True if updated, False if editor does not exist
        """
        if editor_name not in self.settings.get("editors", {}):
            return False

        associations = self.settings.get("editor_associations", {})
        associations[editor_name] = [ext.lower() for ext in extensions]
        self.settings["editor_associations"] = associations
        return True

    def get_auto_select_editor(self) -> bool:
        """
        Determine whether an editor should be auto-selected on file open.

        Args:
            None

        Returns:
            True if auto-select is enabled, False otherwise
        """
        return self.settings.get("auto_select_editor", True)

    def set_auto_select_editor(self, value: bool) -> None:
        """
        Set whether to auto-select an editor on file open.

        Args:
            value: True to auto-select, False to prompt

        Returns:
            None
        """
        self.settings["auto_select_editor"] = value

    def get_show_hidden_files(self) -> bool:
        """
        Determine whether hidden files should be shown.

        Args:
            None

        Returns:
            True if hidden files are visible, False otherwise
        """
        return self.settings.get("show_hidden_files", False)

    def set_show_hidden_files(self, value: bool) -> None:
        """
        Set whether to show hidden files.

        Args:
            value: True to show hidden files, False to hide

        Returns:
            None
        """
        self.settings["show_hidden_files"] = value

    def get_show_system_files(self) -> bool:
        """
        Determine whether system files should be shown.

        Args:
            None

        Returns:
            True if system files are visible, False otherwise
        """
        return self.settings.get("show_system_files", False)

    def set_show_system_files(self, value: bool) -> None:
        """
        Set whether to show system files.

        Args:
            value: True to show system files, False to hide

        Returns:
            None
        """
        self.settings["show_system_files"] = value

    def get_preview_pane_visible(self) -> bool:
        """
        Determine whether the preview pane is visible.

        Args:
            None

        Returns:
            True if preview pane is visible, False otherwise
        """
        return self.settings.get("preview_pane_visible", True)

    def set_preview_pane_visible(self, value: bool) -> None:
        """
        Set whether the preview pane is visible.

        Args:
            value: True to show, False to hide

        Returns:
            None
        """
        self.settings["preview_pane_visible"] = value

    def get_preview_max_size_mb(self) -> float:
        """
        Get maximum file size for preview in megabytes.

        Args:
            None

        Returns:
            Maximum preview size in MB
        """
        return self.settings.get("preview_max_size_mb", 1.0)

    def set_preview_max_size_mb(self, size_mb: float) -> None:
        """
        Set maximum file size for preview in megabytes.

        Args:
            size_mb: Desired maximum size in MB (clamped between 0.1 and 10.0)

        Returns:
            None
        """
        self.settings["preview_max_size_mb"] = max(0.1, min(size_mb, 10.0))

    def get_preview_max_size_bytes(self) -> int:
        """
        Get maximum file size for preview in bytes.

        Args:
            None

        Returns:
            Maximum preview size in bytes
        """
        return int(self.get_preview_max_size_mb() * 1024 * 1024)

    def get_preview_show_line_numbers(self) -> bool:
        """
        Determine whether line numbers are shown in preview.

        Args:
            None

        Returns:
            True if line numbers are shown, False otherwise
        """
        return self.settings.get("preview_show_line_numbers", True)

    def set_preview_show_line_numbers(self, value: bool) -> None:
        """
        Set whether to show line numbers in preview.

        Args:
            value: True to show line numbers, False to hide

        Returns:
            None
        """
        self.settings["preview_show_line_numbers"] = value

    def get_preview_enabled_types(self) -> dict[str, bool]:
        """
        Get enabled preview types.

        Args:
            None

        Returns:
            Mapping of preview types to enabled flags
        """
        default = {"text_code": True, "images": True, "documents": True}
        return self.settings.get("preview_enabled_types", default)

    def set_preview_enabled_types(self, types: dict[str, bool]) -> None:
        """
        Set enabled preview types.

        Args:
            types: Mapping of preview type names to enabled flags

        Returns:
            None
        """
        self.settings["preview_enabled_types"] = types

    def is_preview_type_enabled(self, type_name: str) -> bool:
        """
        Check if a specific preview type is enabled.

        Args:
            type_name: One of 'text_code', 'images', 'documents'

        Returns:
            True if the type is enabled, False otherwise
        """
        enabled_types = self.get_preview_enabled_types()
        return enabled_types.get(type_name, True)

    def set_preview_type_enabled(self, type_name: str, enabled: bool) -> None:
        """
        Set whether a specific preview type is enabled.

        Args:
            type_name: One of 'text_code', 'images', 'documents'
            enabled: Whether to enable the preview type

        Returns:
            None
        """
        enabled_types = self.get_preview_enabled_types()
        enabled_types[type_name] = enabled
        self.set_preview_enabled_types(enabled_types)

    def get_preview_disabled_extensions(self) -> list[str]:
        """
        Get list of file extensions disabled for preview.

        Args:
            None

        Returns:
            List of extensions (without dots) that are disabled
        """
        return self.settings.get("preview_disabled_extensions", [])

    def set_preview_disabled_extensions(self, extensions: list[str]) -> None:
        """
        Set list of file extensions disabled for preview.

        Args:
            extensions: List of extensions (without dots) to disable

        Returns:
            None
        """
        normalized = [ext.lower().lstrip(".") for ext in extensions]
        self.settings["preview_disabled_extensions"] = normalized

    def add_disabled_extension(self, extension: str) -> bool:
        """
        Add a file extension to the disabled list.

        Args:
            extension: File extension to disable (with or without dot)

        Returns:
            True if added, False if already in list
        """
        ext = extension.lower().lstrip(".")
        disabled = self.get_preview_disabled_extensions()
        if ext not in disabled:
            disabled.append(ext)
            self.set_preview_disabled_extensions(disabled)
            return True
        return False

    def remove_disabled_extension(self, extension: str) -> bool:
        """
        Remove a file extension from the disabled list.

        Args:
            extension: File extension to enable (with or without dot)

        Returns:
            True if removed, False if not in list
        """
        ext = extension.lower().lstrip(".")
        disabled = self.get_preview_disabled_extensions()
        if ext in disabled:
            disabled.remove(ext)
            self.set_preview_disabled_extensions(disabled)
            return True
        return False

    def is_extension_disabled(self, extension: str) -> bool:
        """
        Check if a file extension is disabled for preview.

        Args:
            extension: File extension to check (with or without dot)

        Returns:
            True if disabled, False otherwise
        """
        ext = extension.lower().lstrip(".")
        return ext in self.get_preview_disabled_extensions()

    def get_show_tray_notification(self) -> bool:
        """
        Determine whether tray notification should show on minimize.

        Args:
            None

        Returns:
            True if tray notification is enabled, False otherwise
        """
        return self.settings.get("show_tray_notification", True)

    def set_show_tray_notification(self, value: bool) -> None:
        """
        Set whether to show tray notification when minimizing.

        Args:
            value: True to enable, False to disable

        Returns:
            None
        """
        self.settings["show_tray_notification"] = value

    def get_window_geometry(self) -> dict[str, int]:
        """
        Get saved window geometry.

        Args:
            None

        Returns:
            Mapping containing width, height, x, and y
        """
        return self.settings.get("window_geometry", self.DEFAULT_SETTINGS["window_geometry"])

    def set_window_geometry(self, width: int, height: int, x: int, y: int) -> None:
        """
        Save window geometry.

        Args:
            width: Window width in pixels
            height: Window height in pixels
            x: Window X position
            y: Window Y position

        Returns:
            None
        """
        self.settings["window_geometry"] = {"width": width, "height": height, "x": x, "y": y}

    def get_last_path(self, pane: str = "left") -> str:
        """
        Get last visited directory path for a specific pane.

        Args:
            pane: Which pane ('left' or 'right')

        Returns:
            Last path for the specified pane
        """
        key = f"last_path_{pane}"
        return self.settings.get(key, "")

    def set_last_path(self, path: str, pane: str = "left") -> None:
        """
        Save last visited directory path for a specific pane.

        Args:
            path: Directory path to save
            pane: Which pane ('left' or 'right')

        Returns:
            None
        """
        key = f"last_path_{pane}"
        self.settings[key] = path

    def get_sort_settings(self) -> dict[str, str]:
        """
        Get current sort settings.

        Args:
            None

        Returns:
            Mapping with criteria, order, and folders_first
        """
        return {
            "criteria": self.settings.get("sort_criteria", "name"),
            "order": self.settings.get("sort_order", "asc"),
            "folders_first": self.settings.get("folders_first", True),
        }

    def set_sort_settings(self, criteria: str, order: str, folders_first: bool) -> None:
        """
        Save sort settings.

        Args:
            criteria: Sort criteria key
            order: Sort order key
            folders_first: Whether to list folders before files

        Returns:
            None
        """
        self.settings["sort_criteria"] = criteria
        self.settings["sort_order"] = order
        self.settings["folders_first"] = folders_first

    def get_group_criteria(self) -> str:
        """
        Get current grouping criteria.

        Args:
            None

        Returns:
            Grouping criteria key
        """
        return self.settings.get("group_criteria", "none")

    def set_group_criteria(self, criteria: str) -> None:
        """
        Set grouping criteria.

        Args:
            criteria: Grouping criteria key

        Returns:
            None
        """
        self.settings["group_criteria"] = criteria

    def get_recent_folders(self) -> list[str]:
        """
        Get list of recently visited folders.

        Args:
            None

        Returns:
            List of recent folder paths
        """
        return self.settings.get("recent_folders", [])

    def add_recent_folder(self, folder_path: str) -> None:
        """
        Add a folder to the recent folders list.

        Args:
            folder_path: Folder path to add

        Returns:
            None
        """
        recent = self.settings.get("recent_folders", [])

        if folder_path in recent:
            recent.remove(folder_path)

        recent.insert(0, folder_path)

        self.settings["recent_folders"] = recent[:5]

    def clear_recent_folders(self) -> None:
        """
        Clear all recent folders.

        Args:
            None

        Returns:
            None
        """
        self.settings["recent_folders"] = []

    def get_favorite_folders(self) -> list[str]:
        """
        Get list of favorite folders.

        Args:
            None

        Returns:
            List of favorite folder paths
        """
        return self.settings.get("favorite_folders", [])

    def add_favorite_folder(self, folder_path: str) -> bool:
        """
        Add a folder to favorites.

        Args:
            folder_path: Folder path to add

        Returns:
            True if added, False if already exists
        """
        favorites = self.settings.get("favorite_folders", [])

        if folder_path not in favorites:
            favorites.append(folder_path)
            self.settings["favorite_folders"] = favorites
            return True
        return False

    def remove_favorite_folder(self, folder_path: str) -> bool:
        """
        Remove a folder from favorites.

        Args:
            folder_path: Folder path to remove

        Returns:
            True if removed, False if not found
        """
        favorites = self.settings.get("favorite_folders", [])

        if folder_path in favorites:
            favorites.remove(folder_path)
            self.settings["favorite_folders"] = favorites
            return True
        return False

    def is_favorite(self, folder_path: str) -> bool:
        """
        Check if a folder is in favorites.

        Args:
            folder_path: Folder path to check

        Returns:
            True if folder is a favorite, False otherwise
        """
        return folder_path in self.settings.get("favorite_folders", [])

    def clear_favorite_folders(self) -> None:
        """
        Clear all favorite folders.

        Args:
            None

        Returns:
            None
        """
        self.settings["favorite_folders"] = []

    def get_shortcuts(self) -> dict[str, str]:
        """
        Get all keyboard shortcuts.

        Args:
            None

        Returns:
            Mapping of action identifiers to shortcuts
        """
        return self.settings.get("shortcuts", self.DEFAULT_SETTINGS["shortcuts"])

    def get_shortcut(self, action: str) -> str:
        """
        Get shortcut for a specific action.

        Args:
            action: Action identifier

        Returns:
            Shortcut string or empty string if not set
        """
        shortcuts = self.get_shortcuts()
        return shortcuts.get(action, "")

    def set_shortcut(self, action: str, shortcut: str) -> None:
        """
        Set shortcut for a specific action.

        Args:
            action: Action identifier
            shortcut: Shortcut string

        Returns:
            None
        """
        shortcuts = self.settings.get("shortcuts", {})
        shortcuts[action] = shortcut
        self.settings["shortcuts"] = shortcuts

    def reset_shortcuts(self) -> None:
        """
        Reset all shortcuts to defaults.

        Args:
            None

        Returns:
            None
        """
        self.settings["shortcuts"] = deepcopy(self.DEFAULT_SETTINGS["shortcuts"])

    def get_run_at_startup(self) -> bool:
        """
        Determine whether the app should run at Windows startup.

        Args:
            None

        Returns:
            True if startup is enabled, False otherwise
        """
        return self.settings.get("run_at_startup", False)

    def set_run_at_startup(self, enabled: bool) -> bool:
        """
        Enable or disable running at Windows startup.

        Args:
            enabled: True to enable startup, False to disable

        Returns:
            True if successful, False otherwise
        """
        self.settings["run_at_startup"] = enabled

        reg_key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        app_name = "Python Explorer"

        try:
            if getattr(sys, "frozen", False):
                app_path = f'"{sys.executable}" --minimized'
            else:
                python_exe = sys.executable.replace("python.exe", "pythonw.exe")
                if not Path(python_exe).exists():
                    python_exe = sys.executable
                script_path = Path(__file__).parent.parent / "main.py"
                app_path = f'"{python_exe}" "{script_path}" --minimized'

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                reg_key_path,
                0,
                winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE,
            )

            if enabled:
                winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, app_path)
            else:
                try:
                    winreg.DeleteValue(key, app_name)
                except FileNotFoundError:
                    pass

            winreg.CloseKey(key)
            return True

        except Exception as e:
            print(f"Error setting startup: {e}")
            return False
