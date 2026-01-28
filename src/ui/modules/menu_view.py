"""Menu bar view for the application."""

from pathlib import Path

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import QFileDialog, QMenuBar, QMessageBox


class MenuView(QMenuBar):
    """
    Custom menu bar with integrated menu actions.

    Attributes:
        parent_window: Parent main window instance
        show_hidden_action: Action for hidden files toggle
        show_system_action: Action for system files toggle
        show_preview_action: Action for preview pane toggle
    """

    refresh_requested = pyqtSignal()

    def __init__(self, parent=None):
        """
        Initialize the menu bar and build menus.

        Args:
            parent: Parent widget

        Returns:
            None
        """
        super().__init__(parent)
        self.parent_window = parent
        self.show_hidden_action = None
        self.show_system_action = None
        self.show_preview_action = None
        self._create_menus()

    def _create_menus(self) -> None:
        """
        Create all menu items.

        Args:
            None

        Returns:
            None
        """
        if not self.parent_window:
            return

        file_menu = self.addMenu("&File")

        open_action = QAction("&Open Location...", self)
        open_action.setShortcut(QKeySequence("Ctrl+O"))
        open_action.triggered.connect(self.open_location)
        file_menu.addAction(open_action)

        file_menu.addSeparator()

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.parent_window.close)
        file_menu.addAction(exit_action)

        navigate_menu = self.addMenu("&Navigate")

        back_action = QAction("&Back", self)
        back_action.setShortcut(QKeySequence("Alt+Left"))
        back_action.triggered.connect(self._go_back)
        navigate_menu.addAction(back_action)

        forward_action = QAction("&Forward", self)
        forward_action.setShortcut(QKeySequence("Alt+Right"))
        forward_action.triggered.connect(self._go_forward)
        navigate_menu.addAction(forward_action)

        view_menu = self.addMenu("&View")

        self.show_hidden_action = QAction("Show &Hidden Files", self)
        self.show_hidden_action.setCheckable(True)
        self.show_hidden_action.setChecked(self.parent_window.settings.get_show_hidden_files())
        self.show_hidden_action.triggered.connect(self.toggle_hidden_files)
        view_menu.addAction(self.show_hidden_action)

        self.show_system_action = QAction("Show &System Files", self)
        self.show_system_action.setCheckable(True)
        self.show_system_action.setChecked(self.parent_window.settings.get_show_system_files())
        self.show_system_action.triggered.connect(self.toggle_system_files)
        view_menu.addAction(self.show_system_action)

        view_menu.addSeparator()

        self.show_preview_action = QAction("Show &Preview Pane", self)
        self.show_preview_action.setCheckable(True)
        self.show_preview_action.setChecked(self.parent_window.settings.get_preview_pane_visible())
        self.show_preview_action.setShortcut(QKeySequence("Ctrl+P"))
        self.show_preview_action.triggered.connect(self.toggle_preview_pane)
        view_menu.addAction(self.show_preview_action)

        view_menu.addSeparator()

        refresh_action = QAction("&Refresh", self)
        refresh_action.setShortcut(QKeySequence("F5"))
        refresh_action.triggered.connect(self.refresh)
        view_menu.addAction(refresh_action)

        tools_menu = self.addMenu("&Tools")

        settings_action = QAction("&Settings...", self)
        settings_action.setShortcut(QKeySequence("Ctrl+,"))
        settings_action.triggered.connect(self.open_settings)
        tools_menu.addAction(settings_action)

        help_menu = self.addMenu("&Help")

        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def _go_back(self) -> None:
        """
        Navigate backward in history.

        Args:
            None

        Returns:
            None
        """
        if self.parent_window and hasattr(self.parent_window, "navigation_handler"):
            self.parent_window.navigation_handler.go_back()

    def _go_forward(self) -> None:
        """
        Navigate forward in history.

        Args:
            None

        Returns:
            None
        """
        if self.parent_window and hasattr(self.parent_window, "navigation_handler"):
            self.parent_window.navigation_handler.go_forward()

    def open_location(self) -> None:
        """
        Open a directory selection dialog.

        Args:
            None

        Returns:
            None
        """
        if not self.parent_window:
            return

        path = QFileDialog.getExistingDirectory(
            self.parent_window,
            "Select Directory",
            str(self.parent_window.pane_manager.get_current_path("left")),
        )
        if path:
            self.parent_window.navigation_handler.navigate_to(
                Path(path), self.parent_window.pane_manager.active_pane
            )

    def open_settings(self) -> None:
        """
        Open the settings dialog.

        Args:
            None

        Returns:
            None
        """
        if not self.parent_window:
            return

        from src.ui.dialogs.settings_dialog import SettingsDialog

        dialog = SettingsDialog(self.parent_window.settings, self.parent_window)
        if dialog.exec():
            self.parent_window.file_list_left.file_manager.show_hidden = (
                self.parent_window.settings.get_show_hidden_files()
            )
            self.parent_window.file_list_left.file_manager.show_system = (
                self.parent_window.settings.get_show_system_files()
            )
            self.parent_window.file_list_right.file_manager.show_hidden = (
                self.parent_window.settings.get_show_hidden_files()
            )
            self.parent_window.file_list_right.file_manager.show_system = (
                self.parent_window.settings.get_show_system_files()
            )
            self.refresh()

    def refresh(self) -> None:
        """
        Refresh the current directory views.

        Args:
            None

        Returns:
            None
        """
        if not self.parent_window:
            return

        self.parent_window.file_list_left.refresh()
        self.parent_window.file_list_right.refresh()
        if hasattr(self.parent_window, "navigation_handler"):
            self.parent_window.navigation_handler._update_status_bar("left")
            self.parent_window.navigation_handler._update_status_bar("right")
        self.refresh_requested.emit()

    def toggle_hidden_files(self, checked: bool) -> None:
        """
        Toggle hidden files visibility.

        Args:
            checked: True to show hidden files, False to hide

        Returns:
            None
        """
        if not self.parent_window:
            return

        self.parent_window.settings.set_show_hidden_files(checked)
        self.parent_window.file_list_left.file_manager.show_hidden = checked
        self.parent_window.file_list_right.file_manager.show_hidden = checked
        self.refresh()

    def toggle_system_files(self, checked: bool) -> None:
        """
        Toggle system files visibility.

        Args:
            checked: True to show system files, False to hide

        Returns:
            None
        """
        if not self.parent_window:
            return

        self.parent_window.settings.set_show_system_files(checked)
        self.parent_window.file_list_left.file_manager.show_system = checked
        self.parent_window.file_list_right.file_manager.show_system = checked
        self.refresh()

    def toggle_preview_pane(self, checked: bool) -> None:
        """
        Toggle preview pane visibility.

        Args:
            checked: True to show the preview pane, False to hide

        Returns:
            None
        """
        if not self.parent_window:
            return

        self.parent_window.toggle_preview_pane(checked)

    def show_about(self) -> None:
        """
        Show the About dialog.

        Args:
            None

        Returns:
            None
        """
        if not self.parent_window:
            return

        QMessageBox.about(
            self.parent_window,
            "About Python Explorer",
            "Python Explorer v1.0.0\n\n"
            "A fast file browser for Windows built with Python and PyQt6.\n\n"
            "© 2025 TheN3RO",
        )
