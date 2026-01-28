"""
Event handler for managing signal connections and event handling.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QInputDialog

if TYPE_CHECKING:
    from src.ui.main_window import MainWindow


class EventHandler:
    """
    Handle signal connections and event processing.

    Attributes:
        window: Parent main window instance
    """

    def __init__(self, window: "MainWindow"):
        """
        Initialize the event handler.

        Args:
            window: Main window instance

        Returns:
            None
        """
        self.window = window

    def connect_signals(self) -> None:
        """
        Connect UI signals and event handlers.

        Args:
            None

        Returns:
            None
        """
        self.window.sidebar.folder_selected.connect(self.on_sidebar_folder_selected)

        self.window.sidebar.focusInEvent = lambda e: self.window.pane_manager.on_pane_focused(
            "sidebar", e
        )
        self.window.file_list_left.focusInEvent = (
            lambda e: self.window.pane_manager.on_pane_focused("left", e)
        )
        self.window.file_list_right.focusInEvent = (
            lambda e: self.window.pane_manager.on_pane_focused("right", e)
        )

        self.window.btn_up_left.clicked.connect(
            lambda: self.window.navigation_handler.go_up("left")
        )
        self.window.btn_go_left.clicked.connect(
            lambda: self.window.navigation_handler.navigate_from_address_bar("left")
        )
        self.window.address_bar_left.returnPressed.connect(
            lambda: self.window.navigation_handler.navigate_from_address_bar("left")
        )
        self.window.file_list_left.item_double_clicked.connect(
            lambda path: self.on_item_double_clicked(path, "left")
        )
        self.window.file_list_left.item_selected.connect(
            lambda path: self.on_item_selected(path, "left")
        )
        self.window.file_list_left.context_menu_requested.connect(
            lambda path, pos: self.window.context_menu_handler.show_file_context_menu(
                path, pos, "left"
            )
        )
        self.window.file_list_left.go_up_requested.connect(
            lambda: self.window.navigation_handler.go_up("left")
        )

        self.window.btn_up_right.clicked.connect(
            lambda: self.window.navigation_handler.go_up("right")
        )
        self.window.btn_go_right.clicked.connect(
            lambda: self.window.navigation_handler.navigate_from_address_bar("right")
        )
        self.window.address_bar_right.returnPressed.connect(
            lambda: self.window.navigation_handler.navigate_from_address_bar("right")
        )
        self.window.file_list_right.item_double_clicked.connect(
            lambda path: self.on_item_double_clicked(path, "right")
        )
        self.window.file_list_right.item_selected.connect(
            lambda path: self.on_item_selected(path, "right")
        )
        self.window.file_list_right.context_menu_requested.connect(
            lambda path, pos: self.window.context_menu_handler.show_file_context_menu(
                path, pos, "right"
            )
        )
        self.window.file_list_right.go_up_requested.connect(
            lambda: self.window.navigation_handler.go_up("right")
        )

        self.window.file_list_left.itemSelectionChanged.connect(
            lambda: self.update_toolbar_actions_visibility("left")
        )
        self.window.file_list_right.itemSelectionChanged.connect(
            lambda: self.update_toolbar_actions_visibility("right")
        )

    def on_sidebar_folder_selected(self, path: Path, pane: str) -> None:
        """
        Handle folder selection from the sidebar.

        Args:
            path: Selected folder path
            pane: Target pane identifier

        Returns:
            None
        """
        self.window.pane_manager.active_pane = pane
        self.window.navigation_handler.navigate_to(path, pane)

    def on_item_double_clicked(self, path: Path, pane: str) -> None:
        """
        Handle a double-click on a file system item.

        Args:
            path: Path of the clicked item
            pane: Pane identifier

        Returns:
            None
        """
        self.window.pane_manager.active_pane = pane
        if path.is_dir():
            self.window.navigation_handler.navigate_to(path, pane)
        elif path.is_file():
            auto_select_editor = self.window.settings.get_auto_select_editor()
            editors = self.window.file_launcher.get_available_editors_for_file(path)

            if editors:
                if auto_select_editor:
                    self.window.file_launcher.open_file(path, editors[0])
                else:
                    selected_editor = self._show_editor_selection_dialog(path, editors)
                    if selected_editor:
                        self.window.file_launcher.open_file(path, selected_editor)
            else:
                self.window.file_launcher.open_file(path)

    def on_item_selected(self, path: Path, pane: str) -> None:
        """
        Handle selection changes in a pane.

        Args:
            path: Selected item path
            pane: Pane identifier

        Returns:
            None
        """
        self.window.pane_manager.active_pane = pane
        if path.is_file():
            size = path.stat().st_size
            self.window.status_bar.showMessage(
                f"[{pane.upper()}] {path.name} - {self._format_size(size)}"
            )
            self.window.update_preview(path)
        else:
            self.window.status_bar.showMessage(f"[{pane.upper()}] {path.name} - Folder")
            if hasattr(self.window, "preview_widget"):
                self.window.preview_widget.clear_preview()

    def _format_size(self, size: int) -> str:
        """
        Format a file size into a human-readable string.

        Args:
            size: Size in bytes

        Returns:
            Human-readable size string
        """
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"

    def _show_editor_selection_dialog(self, path: Path, editors: list) -> str:
        """
        Show a dialog to select an editor for opening the file.

        Args:
            path: Path to the file being opened
            editors: List of available editor names

        Returns:
            Selected editor name or None if cancelled
        """
        editor, ok = QInputDialog.getItem(
            self.window,
            "Select Editor",
            f"Choose an editor to open '{path.name}':",
            editors,
            0,
            False,
        )
        return editor if ok else None

    def update_toolbar_actions_visibility(self, pane: str = None) -> None:
        """
        Update toolbar action visibility based on selection state.

        Args:
            pane: Pane identifier to activate before checking selection

        Returns:
            None
        """
        if pane:
            self.window.pane_manager.active_pane = pane

        file_list = self.window.pane_manager.get_active_file_list()
        selected_items = file_list.selectedItems()
        has_selection = len(selected_items) > 0

        self.window.toolbar.update_actions_visibility(has_selection)
