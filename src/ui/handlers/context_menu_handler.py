"""
Context menu handler for file and directory context menus.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMenu, QMessageBox

if TYPE_CHECKING:
    from src.ui.main_window import MainWindow


class ContextMenuHandler:
    """
    Handle context menu operations for files and directories.

    Attributes:
        window: Parent main window instance
    """

    def __init__(self, window: "MainWindow"):
        """
        Initialize the context menu handler.

        Args:
            window: Main window instance
        """
        self.window = window

    def show_file_context_menu(self, path: Path, position, pane: str) -> None:
        """
        Show a context menu for a file or directory.

        Args:
            path: Target path for menu actions
            position: Screen position for the menu
            pane: Active pane identifier
        """
        self.window.pane_manager.active_pane = pane
        menu = QMenu(self.window)

        if path.is_file():
            open_action = QAction("Open", self.window)
            open_action.triggered.connect(lambda: self.window.file_launcher.open_file(path))
            menu.addAction(open_action)

            editors = self.window.file_launcher.get_available_editors_for_file(path)
            if editors:
                open_with_menu = menu.addMenu("Open With")
                for editor in editors:
                    action = QAction(editor, self.window)
                    action.triggered.connect(
                        lambda checked, e=editor: self.window.file_launcher.open_file(path, e)
                    )
                    open_with_menu.addAction(action)

            menu.addSeparator()

        if path.is_dir():
            open_in_explorer = QAction("Open in Explorer", self.window)
            open_in_explorer.triggered.connect(
                lambda: self.window.file_launcher.open_directory(path)
            )
            menu.addAction(open_in_explorer)

            open_in_terminal = QAction("Open in Terminal", self.window)
            open_in_terminal.triggered.connect(
                lambda: self.window.file_launcher.open_in_terminal(path)
            )
            menu.addAction(open_in_terminal)

            editors = self.window.file_launcher.get_available_editors_for_directory()
            if editors:
                open_with_menu = menu.addMenu("Open With")
                for editor in editors:
                    action = QAction(editor, self.window)
                    action.triggered.connect(
                        lambda checked, e=editor: self.window.file_launcher.open_directory_with_editor(path, e)
                    )
                    open_with_menu.addAction(action)

            menu.addSeparator()

            if self.window.settings.is_favorite(str(path)):
                remove_fav = QAction("Remove from Favorites", self.window)
                remove_fav.triggered.connect(lambda: self.remove_from_favorites(path))
                menu.addAction(remove_fav)
            else:
                add_fav = QAction("Add to Favorites", self.window)
                add_fav.triggered.connect(lambda: self.add_to_favorites(path))
                menu.addAction(add_fav)

            menu.addSeparator()

        cut_action = QAction("Cut", self.window)
        cut_action.triggered.connect(lambda: self.cut_item(path))
        menu.addAction(cut_action)

        copy_action = QAction("Copy", self.window)
        copy_action.triggered.connect(lambda: self.copy_item(path))
        menu.addAction(copy_action)

        if self.window.shell_ops.check_clipboard_has_files():
            paste_action = QAction("Paste", self.window)
            paste_action.triggered.connect(
                lambda: self.paste_items(path if path.is_dir() else path.parent)
            )
            menu.addAction(paste_action)

        menu.addSeparator()

        rename_action = QAction("Rename", self.window)
        rename_action.triggered.connect(lambda: self.rename_item(path))
        menu.addAction(rename_action)

        delete_action = QAction("Delete (to Recycle Bin)", self.window)
        delete_action.triggered.connect(lambda: self.delete_item(path))
        menu.addAction(delete_action)

        menu.addSeparator()

        properties_action = QAction("Properties", self.window)
        properties_action.triggered.connect(
            lambda: self.window.shell_ops.open_properties_dialog(path)
        )
        menu.addAction(properties_action)

        menu.exec(position)

    def delete_item(self, path: Path) -> None:
        """
        Move a file or directory to the Recycle Bin.

        Args:
            path: Path to delete
        """
        reply = QMessageBox.question(
            self.window,
            "Confirm Delete",
            f"Move '{path.name}' to Recycle Bin?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            if self.window.shell_ops.send_to_recycle_bin(path):
                file_list = self.window.pane_manager.get_active_file_list()
                file_list.refresh()
                self.window.status_bar.showMessage(f"Moved '{path.name}' to Recycle Bin")
            else:
                QMessageBox.warning(self.window, "Error", "Failed to delete item")

    def add_to_favorites(self, path: Path) -> None:
        """
        Add a folder to favorites.

        Args:
            path: Folder path to add
        """
        if self.window.settings.add_favorite_folder(str(path)):
            self.window.settings.save()
            self.window.sidebar.refresh()
            QMessageBox.information(
                self.window, "Added to Favorites", f"{path.name} has been added to your favorites."
            )
        else:
            QMessageBox.information(
                self.window, "Already in Favorites", f"{path.name} is already in your favorites."
            )

    def remove_from_favorites(self, path: Path) -> None:
        """
        Remove a folder from favorites.

        Args:
            path: Folder path to remove
        """
        if self.window.settings.remove_favorite_folder(str(path)):
            self.window.settings.save()
            self.window.sidebar.refresh()
            QMessageBox.information(
                self.window,
                "Removed from Favorites",
                f"{path.name} has been removed from your favorites.",
            )

    def cut_item(self, path: Path) -> None:
        """
        Cut an item to the clipboard.

        Args:
            path: Path to cut
        """
        if self.window.shell_ops.cut_to_clipboard([path]):
            self.window.status_bar.showMessage(f"Cut '{path.name}' to clipboard")

    def copy_item(self, path: Path) -> None:
        """
        Copy an item to the clipboard.

        Args:
            path: Path to copy
        """
        if self.window.shell_ops.copy_to_clipboard([path]):
            self.window.status_bar.showMessage(f"Copied '{path.name}' to clipboard")

    def paste_items(self, destination: Path) -> None:
        """
        Paste clipboard items to a destination.

        Args:
            destination: Destination directory or child path
        """
        if not destination.is_dir():
            destination = destination.parent

        if self.window.shell_ops.paste_from_clipboard(destination):
            self.window.status_bar.showMessage("Pasted successfully")
            file_list = self.window.pane_manager.get_active_file_list()
            file_list.refresh()
        else:
            self.window.status_bar.showMessage("Paste failed or clipboard is empty")

    def rename_item(self, path: Path) -> None:
        """
        Trigger rename mode for the active selection.

        Args:
            path: Target path used to set selection context
        """
        file_list = self.window.pane_manager.get_active_file_list()
        file_list.start_rename_mode()
