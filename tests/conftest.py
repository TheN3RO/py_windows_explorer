"""
Pytest configuration and fixtures.
"""
import pytest
import tempfile
from pathlib import Path
from src.config.settings import Settings
from src.core.file_manager import FileManager


@pytest.fixture
def temp_dir():
    """
    Create a temporary directory for testing.

    Args:
        None

    Returns:
        Path to temporary directory
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def temp_config_path(temp_dir):
    """
    Create a temporary settings file path.

    Args:
        temp_dir: Temporary directory fixture

    Returns:
        Path to temporary config file
    """
    return temp_dir / "config.json"


@pytest.fixture
def settings_instance(temp_config_path):
    """
    Create a Settings instance with temporary config.

    Args:
        temp_config_path: Path to temporary config file

    Returns:
        Initialized Settings instance
    """
    return Settings(config_path=temp_config_path)


@pytest.fixture
def file_manager_instance():
    """
    Create a FileManager instance.

    Args:
        None

    Returns:
        Initialized FileManager instance
    """
    return FileManager()


@pytest.fixture
def sample_files(temp_dir):
    """
    Create sample files and directories for testing.

    Args:
        temp_dir: Temporary directory fixture

    Returns:
        Dictionary with paths to sample files
    """
    (temp_dir / "subdir").mkdir()
    
    (temp_dir / "test.txt").write_text("Test content")
    (temp_dir / "test.py").write_text("print('hello')")
    (temp_dir / "test.json").write_text('{"key": "value"}')
    (temp_dir / "subdir" / "nested.txt").write_text("Nested content")
    
    return {
        "root": temp_dir,
        "txt_file": temp_dir / "test.txt",
        "py_file": temp_dir / "test.py",
        "json_file": temp_dir / "test.json",
        "subdir": temp_dir / "subdir",
        "nested_file": temp_dir / "subdir" / "nested.txt"
    }
