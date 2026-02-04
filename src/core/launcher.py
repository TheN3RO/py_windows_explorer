"""
File launcher for opening files with custom editors.
"""

import os
import subprocess
from pathlib import Path

from src.config.settings import Settings


class FileLauncher:
    """
    Handle launching files with custom or default applications.

    Attributes:
        settings: Settings instance providing editor associations
    """

    def __init__(self, settings: Settings):
        """
        Initialize the launcher with settings.

        Args:
            settings: Settings instance used for editor associations
        """
        self.settings = settings

    def open_file(self, file_path: Path, editor_name: str | None = None) -> bool:
        """
        Open a file with a specified editor or the default application.

        Args:
            file_path: Path to the file to open
            editor_name: Name of the custom editor. If None, uses default application

        Returns:
            True if successful, False otherwise
        """
        if not file_path.exists() or not file_path.is_file():
            return False

        try:
            if editor_name:
                return self._open_with_custom_editor(file_path, editor_name)
            return self._open_with_default(file_path)
        except Exception as e:
            print(f"Error opening file: {e}")
            return False

    def open_directory_with_editor(self, dir_path: Path, editor_name: str) -> bool:
        """
        Open a directory with a custom editor.

        Args:
            dir_path: Path to the directory to open
            editor_name: Name of the editor to use

        Returns:
            True if successful, False otherwise
        """
        if not dir_path.exists() or not dir_path.is_dir():
            return False

        try:
            return self._open_with_custom_editor(dir_path, editor_name)
        except Exception as e:
            print(f"Error opening directory with editor: {e}")
            return False

    def _open_with_custom_editor(self, file_path: Path, editor_name: str) -> bool:
        """
        Open a file with a custom editor from settings.

        Args:
            file_path: Path to the file to open
            editor_name: Name of the editor to use

        Returns:
            True if successful, False otherwise
        """
        editors = self.settings.get_editors()

        if editor_name not in editors:
            return False

        editor_path = editors[editor_name]
        if not os.path.exists(editor_path):
            return False

        try:
            subprocess.Popen([editor_path, str(file_path)])
            return True
        except (OSError, subprocess.SubprocessError):
            return False

    def _open_with_default(self, file_path: Path) -> bool:
        """
        Open a file with the default Windows application.

        Args:
            file_path: Path to the file to open

        Returns:
            True if successful, False otherwise
        """
        try:
            os.startfile(str(file_path))
            return True
        except (OSError, AttributeError):
            return False

    def open_directory(self, dir_path: Path) -> bool:
        """
        Open a directory in Windows Explorer.

        Args:
            dir_path: Path to the directory

        Returns:
            True if successful, False otherwise
        """
        if not dir_path.exists() or not dir_path.is_dir():
            return False

        try:
            os.startfile(str(dir_path))
            return True
        except (OSError, AttributeError):
            return False

    def open_in_terminal(self, dir_path: Path) -> bool:
        """
        Open a directory in Windows Terminal or Command Prompt.

        Args:
            dir_path: Path to the directory

        Returns:
            True if successful, False otherwise
        """
        if not dir_path.exists() or not dir_path.is_dir():
            return False

        try:
            try:
                subprocess.Popen(["wt.exe", "-d", str(dir_path)])
            except FileNotFoundError:
                subprocess.Popen(["cmd.exe", "/K", "cd", "/D", str(dir_path)])
            return True
        except (OSError, subprocess.SubprocessError):
            return False

    def get_available_editors_for_file(self, file_path: Path) -> list[str]:
        """
        Get list of custom editors that can open this file type.

        Args:
            file_path: Path to the file

        Returns:
            List of editor names
        """
        extension = file_path.suffix.lower()
        associations = self.settings.get_editor_associations()
        editors = []

        for editor_name, extensions in associations.items():
            if "*" in extensions or extension in extensions:
                editors.append(editor_name)

        return editors

    def get_available_editors_for_directory(self) -> list[str]:
        """
        Get list of custom editors that can open directories.

        Returns:
            List of editor names
        """
        return list(self.settings.get_editors().keys())

    def execute_command(self, command: str, working_dir: Path | None = None) -> bool:
        """
        Execute a shell command.

        Args:
            command: Command to execute
            working_dir: Working directory for the command

        Returns:
            True if successful, False otherwise
        """
        try:
            cwd = str(working_dir) if working_dir else None
            subprocess.Popen(command, cwd=cwd, shell=True)
            return True
        except (OSError, subprocess.SubprocessError):
            return False
