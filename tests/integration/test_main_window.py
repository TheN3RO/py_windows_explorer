"""
Integration tests for MainWindow and handlers.
"""
import pytest
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from src.ui.main_window import MainWindow
from src.config.settings import Settings
from src.config.themes import Themes


@pytest.fixture
def qapp():
    """
    Create QApplication instance for Qt tests.

    Args:
        None

    Returns:
        QApplication instance
    """
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def main_window(qapp, temp_config_path):
    """
    Create MainWindow instance for testing.

    Args:
        qapp: QApplication fixture
        temp_config_path: Temporary config path

    Returns:
        MainWindow instance
    """
    themes = Themes()
    window = MainWindow(themes=themes)
    window.settings = Settings(config_path=temp_config_path)
    window.show()
    yield window
    window.close()


class TestMainWindow:
    """
    Test MainWindow integration.

    Attributes:
        None
    """

    def test_initialization(self, main_window):
        """
        Test MainWindow initializes correctly.

        Args:
            main_window: MainWindow fixture

        Returns:
            None
        """
        assert main_window is not None
        assert main_window.settings is not None
        assert main_window.pane_manager is not None

    def test_window_has_ui_components(self, main_window):
        """
        Test MainWindow has all required UI components.

        Args:
            main_window: MainWindow fixture

        Returns:
            None
        """
        assert hasattr(main_window, 'file_list_left')
        assert hasattr(main_window, 'file_list_right')
        assert hasattr(main_window, 'address_bar_left')
        assert hasattr(main_window, 'address_bar_right')
        assert hasattr(main_window, 'sidebar')
        assert hasattr(main_window, 'toolbar')
        assert hasattr(main_window, 'preview_widget')

    def test_pane_manager_exists(self, main_window):
        """
        Test PaneManager is initialized.

        Args:
            main_window: MainWindow fixture

        Returns:
            None
        """
        assert main_window.pane_manager is not None
        assert main_window.pane_manager.active_pane in ['left', 'right', 'sidebar']

    def test_handlers_exist(self, main_window):
        """
        Test all handlers are initialized.

        Args:
            main_window: MainWindow fixture

        Returns:
            None
        """
        assert hasattr(main_window, 'navigation_handler')
        assert hasattr(main_window, 'context_menu_handler')
        assert hasattr(main_window, 'event_handler')

    def test_preview_pane_toggle(self, main_window):
        """
        Test preview pane can be toggled.

        Args:
            main_window: MainWindow fixture

        Returns:
            None
        """
        initial_visible = main_window.preview_widget.isVisible()
        
        main_window.toggle_preview_pane(not initial_visible)
        assert main_window.preview_widget.isVisible() == (not initial_visible)
        
        main_window.toggle_preview_pane(initial_visible)
        assert main_window.preview_widget.isVisible() == initial_visible
