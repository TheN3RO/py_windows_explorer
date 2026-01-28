"""
Unit tests for FileLauncher class.
"""
import pytest
from pathlib import Path
from src.core.launcher import FileLauncher
from src.config.settings import Settings


class TestFileLauncher:
    """
    Test FileLauncher class functionality.

    Attributes:
        None
    """

    @pytest.fixture
    def launcher(self, settings_instance):
        """
        Create a FileLauncher instance.

        Args:
            settings_instance: Settings fixture

        Returns:
            FileLauncher instance
        """
        return FileLauncher(settings_instance)

    def test_initialization(self, launcher, settings_instance):
        """
        Test FileLauncher initialization.

        Args:
            launcher: FileLauncher fixture
            settings_instance: Settings fixture

        Returns:
            None
        """
        assert launcher.settings == settings_instance

    def test_get_available_editors_for_file(self, launcher, settings_instance, sample_files):
        """
        Test getting available editors for a file.

        Args:
            launcher: FileLauncher fixture
            settings_instance: Settings fixture
            sample_files: Sample files fixture

        Returns:
            None
        """
        settings_instance.add_editor("TextEditor", "C:\\editor.exe", [".txt"])
        settings_instance.add_editor("CodeEditor", "C:\\code.exe", [".py", ".txt"])
        
        editors = launcher.get_available_editors_for_file(sample_files["txt_file"])
        
        assert "TextEditor" in editors
        assert "CodeEditor" in editors

    def test_get_available_editors_wildcard(self, launcher, settings_instance, sample_files):
        """
        Test getting editors with wildcard association.

        Args:
            launcher: FileLauncher fixture
            settings_instance: Settings fixture
            sample_files: Sample files fixture

        Returns:
            None
        """
        settings_instance.add_editor("UniversalEditor", "C:\\editor.exe", ["*"])
        
        editors = launcher.get_available_editors_for_file(sample_files["txt_file"])
        
        assert "UniversalEditor" in editors

    def test_open_file_invalid_path(self, launcher):
        """
        Test opening a nonexistent file.

        Args:
            launcher: FileLauncher fixture

        Returns:
            None
        """
        result = launcher.open_file(Path("C:\\nonexistent.txt"))
        assert not result

    def test_open_directory_invalid_path(self, launcher):
        """
        Test opening a nonexistent directory.

        Args:
            launcher: FileLauncher fixture

        Returns:
            None
        """
        result = launcher.open_directory(Path("C:\\nonexistent"))
        assert not result

    def test_open_in_terminal_invalid_path(self, launcher):
        """
        Test opening terminal in nonexistent directory.

        Args:
            launcher: FileLauncher fixture

        Returns:
            None
        """
        result = launcher.open_in_terminal(Path("C:\\nonexistent"))
        assert not result
