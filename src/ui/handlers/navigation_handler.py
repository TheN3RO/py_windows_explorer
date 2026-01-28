"""
Navigation handler for managing navigation history and directory traversal.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QMessageBox

if TYPE_CHECKING:
    from src.ui.main_window import MainWindow


class NavigationHandler:
    """
    Handle navigation operations and history management.

    Attributes:
        window: Parent main window instance
        navigation_history: List of pane and path tuples
        history_index: Current history index
    """

    def __init__(self, window: "MainWindow"):
        """
        Initialize the navigation handler.

        Args:
            window: Main window instance

        Returns:
            None
        """
        self.window = window
        self.navigation_history: list[tuple[str, Path]] = []
        self.history_index = -1

    def navigate_to(self, path: Path, pane: str = "left", add_to_history: bool = True) -> None:
        """
        Navigate to a directory in the specified pane.

        Args:
            path: Target path
            pane: Target pane identifier
            add_to_history: Whether to record navigation in history

        Returns:
            None
        """
        if path.is_file():
            path = path.parent

        file_list = self.window.pane_manager.get_file_list(pane)
        address_bar = self.window.pane_manager.get_address_bar(pane)

        file_list.set_path(path)
        self.window.pane_manager.set_current_path(pane, path)
        address_bar.setText(str(path))

        self.window.settings.set_last_path(str(path), pane)

        self.window.settings.add_recent_folder(str(path))
        self.window.settings.save()
        self.window.sidebar.refresh()

        if add_to_history:
            self._add_to_history(pane, path)

        self._update_status_bar(pane)

    def go_back(self) -> None:
        """
        Navigate backward in history.

        Args:
            None

        Returns:
            None
        """
        if self.history_index > 0:
            self.history_index -= 1
            pane, path = self.navigation_history[self.history_index]
            self.window.pane_manager.active_pane = pane
            self.navigate_to(path, pane, add_to_history=False)
            self._update_navigation_buttons()

    def go_forward(self) -> None:
        """
        Navigate forward in history.

        Args:
            None

        Returns:
            None
        """
        if self.history_index < len(self.navigation_history) - 1:
            self.history_index += 1
            pane, path = self.navigation_history[self.history_index]
            self.window.pane_manager.active_pane = pane
            self.navigate_to(path, pane, add_to_history=False)
            self._update_navigation_buttons()

    def go_up(self, pane: str) -> None:
        """
        Navigate to the parent directory for a pane.

        Args:
            pane: Target pane identifier

        Returns:
            None
        """
        current_path = self.window.pane_manager.get_current_path(pane)
        parent = current_path.parent
        if parent and parent != current_path:
            self.navigate_to(parent, pane)

    def navigate_from_address_bar(self, pane: str) -> None:
        """
        Navigate to the path entered in the address bar.

        Args:
            pane: Target pane identifier

        Returns:
            None
        """
        address_bar = self.window.pane_manager.get_address_bar(pane)
        path_text = address_bar.text().strip()
        if path_text:
            path = Path(path_text)
            if path.exists():
                self.navigate_to(path, pane)
            else:
                QMessageBox.warning(
                    self.window, "Invalid Path", f"Path does not exist: {path_text}"
                )

    def _add_to_history(self, pane: str, path: Path) -> None:
        """
        Add a navigation entry to history.

        Args:
            pane: Pane identifier
            path: Path to record

        Returns:
            None
        """
        if self.history_index < len(self.navigation_history) - 1:
            self.navigation_history = self.navigation_history[: self.history_index + 1]

        self.navigation_history.append((pane, path))
        self.history_index = len(self.navigation_history) - 1

        self._update_navigation_buttons()

    def _update_navigation_buttons(self) -> None:
        """
        Update the enabled state of navigation buttons.

        Args:
            None

        Returns:
            None
        """
        if hasattr(self.window, "toolbar"):
            self.window.toolbar.btn_back.setEnabled(self.history_index > 0)
            self.window.toolbar.btn_forward.setEnabled(
                self.history_index < len(self.navigation_history) - 1
            )

    def _update_status_bar(self, pane: str) -> None:
        """
        Update the status bar with item counts and pane context.

        Args:
            pane: Pane identifier

        Returns:
            None
        """
        file_list = self.window.pane_manager.get_file_list(pane)
        pane_names = {"sidebar": "Sidebar", "left": "Left Pane", "right": "Right Pane"}
        self.window.status_bar.showMessage(
            f"Active: {pane_names[self.window.pane_manager.active_pane]} | "
            f"[{pane.upper()}] {len(file_list.current_items)} items | "
            f"Use Ctrl+Left/Right to switch panes"
        )
