"""
Sidebar view widget for displaying quick access folders.
"""

import string
from pathlib import Path

from PyQt6.QtCore import QFileInfo, Qt, pyqtSignal
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import QFileIconProvider, QMenu, QMessageBox, QTreeWidget, QTreeWidgetItem

from src.config.settings import Settings
from src.utils import get_asset_path


class SidebarView(QTreeWidget):
    """
    Sidebar widget for quick access to folders.

    Attributes:
        settings: Settings instance for preferences
        icon_provider: Icon provider for folder icons
        icon_expanded: Icon used for expanded sections
        icon_collapsed: Icon used for collapsed sections
        recent_section: Tree section for recent folders
        drives_section: Tree section for drives
        favorites_section: Tree section for favorites
    """

    folder_selected = pyqtSignal(Path, str)

    def __init__(self, settings: Settings, parent=None):
        """
        Initialize the sidebar view.

        Args:
            settings: Settings instance
            parent: Optional parent widget

        Returns:
            None
        """
        super().__init__(parent)

        self.settings = settings
        self.icon_provider = QFileIconProvider()

        self.setObjectName("sidebar")

        self.setMaximumWidth(250)
        self.setMinimumWidth(180)
        self.setHeaderHidden(True)
        self.setIndentation(15)
        self.setAnimated(True)
        self.setRootIsDecorated(False)

        self.icon_expanded = QIcon(str(get_asset_path("icon/angle-square-down.png")))
        self.icon_collapsed = QIcon(str(get_asset_path("icon/angle-square-right.png")))

        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

        self.itemDoubleClicked.connect(self._on_item_double_clicked)

        self.recent_section: QTreeWidgetItem | None = None
        self.drives_section: QTreeWidgetItem | None = None
        self.favorites_section: QTreeWidgetItem | None = None

        self.itemExpanded.connect(self._on_item_expanded)
        self.itemCollapsed.connect(self._on_item_collapsed)

        self.refresh()

    def _on_item_expanded(self, item: QTreeWidgetItem) -> None:
        """
        Update section icon when an item is expanded.

        Args:
            item: Tree item that was expanded

        Returns:
            None
        """
        if item.childCount() > 0 and item.parent() is None:
            item.setIcon(0, self.icon_expanded)

    def _on_item_collapsed(self, item: QTreeWidgetItem) -> None:
        """
        Update section icon when an item is collapsed.

        Args:
            item: Tree item that was collapsed

        Returns:
            None
        """
        if item.childCount() > 0 and item.parent() is None:
            item.setIcon(0, self.icon_collapsed)

    def keyPressEvent(self, event) -> None:
        """
        Handle key press events for navigation.

        Args:
            event: Key press event

        Returns:
            None
        """
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right):
                event.ignore()
                return

        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            item = self.currentItem()
            if item and item.parent() is not None:
                rect = self.visualItemRect(item)
                position = rect.center()
                self._show_context_menu(position)
                return

        super().keyPressEvent(event)

    def refresh(self) -> None:
        """
        Refresh the sidebar content.

        Args:
            None

        Returns:
            None
        """
        self.clear()

        self.recent_section = QTreeWidgetItem(self, ["Recent Folders"])
        self.recent_section.setIcon(0, self.icon_expanded)
        font = self.recent_section.font(0)
        font.setBold(True)
        self.recent_section.setFont(0, font)

        for folder_path in self.settings.get_recent_folders():
            path = Path(folder_path)
            if path.exists():
                item = QTreeWidgetItem(self.recent_section, [path.name])
                item.setIcon(0, self._get_folder_icon(path))
                item.setData(0, Qt.ItemDataRole.UserRole, str(path))
                item.setData(0, Qt.ItemDataRole.UserRole + 1, "recent")
                item.setToolTip(0, str(path))

        self.drives_section = QTreeWidgetItem(self, ["This PC"])
        self.drives_section.setIcon(0, self.icon_expanded)
        font = self.drives_section.font(0)
        font.setBold(True)
        self.drives_section.setFont(0, font)

        for drive_letter in string.ascii_uppercase:
            drive_path = Path(f"{drive_letter}:/")
            if drive_path.exists():
                item = QTreeWidgetItem(self.drives_section, [f"{drive_letter}:"])
                item.setIcon(0, self._get_folder_icon(drive_path))
                item.setData(0, Qt.ItemDataRole.UserRole, str(drive_path))
                item.setData(0, Qt.ItemDataRole.UserRole + 1, "drive")

        home = Path.home()
        common_folders = [
            ("Desktop", home / "Desktop"),
            ("Documents", home / "Documents"),
            ("Downloads", home / "Downloads"),
            ("Pictures", home / "Pictures"),
            ("Music", home / "Music"),
            ("Videos", home / "Videos"),
        ]

        for name, path in common_folders:
            if path.exists():
                item = QTreeWidgetItem(self.drives_section, [name])
                item.setIcon(0, self._get_folder_icon(path))
                item.setData(0, Qt.ItemDataRole.UserRole, str(path))
                item.setData(0, Qt.ItemDataRole.UserRole + 1, "drive")
                item.setToolTip(0, str(path))

        self.favorites_section = QTreeWidgetItem(self, ["Favorites"])
        self.favorites_section.setIcon(0, self.icon_expanded)
        font = self.favorites_section.font(0)
        font.setBold(True)
        self.favorites_section.setFont(0, font)

        for folder_path in self.settings.get_favorite_folders():
            path = Path(folder_path)
            if path.exists():
                item = QTreeWidgetItem(self.favorites_section, [path.name])
                item.setIcon(0, self._get_folder_icon(path))
                item.setData(0, Qt.ItemDataRole.UserRole, str(path))
                item.setData(0, Qt.ItemDataRole.UserRole + 1, "favorite")
                item.setToolTip(0, str(path))

        if self.recent_section:
            self.expandItem(self.recent_section)
        if self.drives_section:
            self.expandItem(self.drives_section)
        if self.favorites_section:
            self.expandItem(self.favorites_section)

    def _get_folder_icon(self, path: Path) -> QIcon:
        """
        Get the system icon for a folder.

        Args:
            path: Folder path

        Returns:
            Folder icon
        """
        return self.icon_provider.icon(QFileInfo(str(path)))

    def _on_item_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """
        Handle double-click on an item.

        Args:
            item: Tree item that was clicked
            column: Column index clicked

        Returns:
            None
        """
        if item.parent() is None:
            return

        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if path_str:
            path = Path(path_str)
            if path.exists():
                self.folder_selected.emit(path, "left")

    def _show_context_menu(self, position) -> None:
        """
        Show context menu for items.

        Args:
            position: Position in widget coordinates

        Returns:
            None
        """
        item = self.itemAt(position)
        if not item or item.parent() is None:
            return

        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if not path_str:
            return

        path = Path(path_str)
        item_type = item.data(0, Qt.ItemDataRole.UserRole + 1)

        menu = QMenu(self)

        open_left = QAction("Open in Left Pane", self)
        open_left.triggered.connect(lambda: self.folder_selected.emit(path, "left"))
        menu.addAction(open_left)

        open_right = QAction("Open in Right Pane", self)
        open_right.triggered.connect(lambda: self.folder_selected.emit(path, "right"))
        menu.addAction(open_right)

        menu.addSeparator()

        if item_type == "favorite":
            remove_fav = QAction("Remove from Favorites", self)
            remove_fav.triggered.connect(lambda: self._remove_from_favorites(path))
            menu.addAction(remove_fav)
        elif item_type in ["recent", "drive"]:
            add_fav = QAction("Add to Favorites", self)
            add_fav.triggered.connect(lambda: self._add_to_favorites(path))
            menu.addAction(add_fav)

        if item_type == "recent":
            menu.addSeparator()
            clear_recent = QAction("Clear Recent Folders", self)
            clear_recent.triggered.connect(self._clear_recent)
            menu.addAction(clear_recent)

        menu.exec(self.viewport().mapToGlobal(position))

    def _add_to_favorites(self, path: Path) -> None:
        """
        Add a folder to favorites.

        Args:
            path: Folder path to add

        Returns:
            None
        """
        if self.settings.add_favorite_folder(str(path)):
            self.settings.save()
            self.refresh()
        else:
            QMessageBox.information(
                self, "Already in Favorites", f"{path.name} is already in your favorites."
            )

    def _remove_from_favorites(self, path: Path) -> None:
        """
        Remove a folder from favorites.

        Args:
            path: Folder path to remove

        Returns:
            None
        """
        if self.settings.remove_favorite_folder(str(path)):
            self.settings.save()
            self.refresh()

    def _clear_recent(self) -> None:
        """
        Clear recent folders and refresh the sidebar.

        Args:
            None

        Returns:
            None
        """
        reply = QMessageBox.question(
            self,
            "Clear Recent Folders",
            "Are you sure you want to clear all recent folders?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.settings.clear_recent_folders()
            self.settings.save()
            self.refresh()
