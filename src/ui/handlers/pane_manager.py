"""
Pane manager for handling pane switching, focus, and styling.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QLineEdit, QTreeWidget

if TYPE_CHECKING:
    from src.ui.main_window import MainWindow
    from src.ui.modules.file_list_view import FileListView


class PaneManager:
    """
    Manage pane switching, focus, and visual styling.

    Attributes:
        window: Parent main window instance
        active_pane: Currently focused pane identifier
        current_path_left: Current left pane path
        current_path_right: Current right pane path
    """

    def __init__(self, window: "MainWindow"):
        """
        Initialize the pane manager and resolve initial paths.

        Args:
            window: Main window instance

        Returns:
            None
        """
        self.window = window
        self.active_pane = "sidebar"

        initial_path = getattr(window, "initial_path", None)
        if initial_path and initial_path.exists():
            self.current_path_left = initial_path
            self.current_path_right = initial_path
        else:
            last_path_left = window.settings.get_last_path("left")
            last_path_right = window.settings.get_last_path("right")

            self.current_path_left = Path(last_path_left) if last_path_left else Path.home()
            self.current_path_right = Path(last_path_right) if last_path_right else Path.home()

    def get_active_file_list(self) -> "FileListView":
        """
        Get the currently active file list view.

        Args:
            None

        Returns:
            Active file list view
        """
        if self.active_pane == "left":
            return self.window.file_list_left
        if self.active_pane == "right":
            return self.window.file_list_right
        return self.window.file_list_left

    def get_file_list(self, pane: str) -> "FileListView":
        """
        Get the file list view for the specified pane.

        Args:
            pane: Pane identifier

        Returns:
            File list view for the pane
        """
        return self.window.file_list_left if pane == "left" else self.window.file_list_right

    def get_address_bar(self, pane: str) -> QLineEdit:
        """
        Get the address bar for the specified pane.

        Args:
            pane: Pane identifier

        Returns:
            Address bar widget
        """
        return self.window.address_bar_left if pane == "left" else self.window.address_bar_right

    def get_current_path(self, pane: str) -> Path:
        """
        Get the current path for the specified pane.

        Args:
            pane: Pane identifier

        Returns:
            Current path for the pane
        """
        return self.current_path_left if pane == "left" else self.current_path_right

    def set_current_path(self, pane: str, path: Path) -> None:
        """
        Set the current path for the specified pane.

        Args:
            pane: Pane identifier
            path: Path to set

        Returns:
            None
        """
        if pane == "left":
            self.current_path_left = path
        else:
            self.current_path_right = path

    def refresh_all(self) -> None:
        """
        Refresh file lists for all panes.

        Args:
            None

        Returns:
            None
        """
        panes = ["left", "right"]
        for pane in panes:
            file_list = self.get_file_list(pane)
            file_list.refresh(restore_selection=True)
        self.window.status_bar.showMessage("Refreshed Panes: " + ", ".join(panes).capitalize())

    def refresh_active_pane(self) -> None:
        """
        Refresh the currently active pane's file list.

        Args:
            None

        Returns:
            None
        """
        if self.active_pane in ("left", "right"):
            file_list = self.get_active_file_list()
            file_list.refresh(restore_selection=True)
            self.window.status_bar.showMessage(f"Refreshed {self.active_pane.capitalize()} Pane")

    def switch_to_next_pane(self) -> None:
        """
        Switch to the next pane in the cycle.

        Args:
            None

        Returns:
            None
        """
        if self.active_pane == "sidebar":
            self.active_pane = "left"
            self.window.file_list_left.setFocus()
            self.update_pane_styles()
        elif self.active_pane == "left":
            self.active_pane = "right"
            self.window.file_list_right.setFocus()
            self.update_pane_styles()
        elif self.active_pane == "right":
            self.active_pane = "sidebar"
            self.window.sidebar.setFocus()
            self.update_pane_styles()

    def switch_to_previous_pane(self) -> None:
        """
        Switch to the previous pane in the cycle.

        Args:
            None

        Returns:
            None
        """
        if self.active_pane == "sidebar":
            self.active_pane = "right"
            self.window.file_list_right.setFocus()
            self.update_pane_styles()
        elif self.active_pane == "right":
            self.active_pane = "left"
            self.window.file_list_left.setFocus()
            self.update_pane_styles()
        elif self.active_pane == "left":
            self.active_pane = "sidebar"
            self.window.sidebar.setFocus()
            self.update_pane_styles()

    def update_pane_styles(self) -> None:
        """
        Update visual styles to highlight the active pane.

        Args:
            None

        Returns:
            None
        """
        self.window.sidebar.setStyleSheet("")
        self.window.file_list_left.setStyleSheet("")
        self.window.file_list_right.setStyleSheet("")

        active_style = self.window.themes.generate_active_pane_style()

        pane_names = {"sidebar": "Sidebar", "left": "Left Pane", "right": "Right Pane"}

        if self.active_pane == "sidebar":
            self.window.sidebar.setStyleSheet(active_style)
        elif self.active_pane == "left":
            self.window.file_list_left.setStyleSheet(active_style)
        elif self.active_pane == "right":
            self.window.file_list_right.setStyleSheet(active_style)

        self.window.status_bar.showMessage(
            f"Active: {pane_names[self.active_pane]} | " f"Use Ctrl+Left/Right to switch panes"
        )

    def on_pane_focused(self, pane: str, event) -> None:
        """
        Handle pane focus events and update styles.

        Args:
            pane: Pane identifier
            event: Focus event instance

        Returns:
            None
        """
        self.active_pane = pane
        self.update_pane_styles()
        if pane == "sidebar":
            QTreeWidget.focusInEvent(self.window.sidebar, event)
        else:
            file_list = self.get_file_list(pane)
            QTreeWidget.focusInEvent(file_list, event)
