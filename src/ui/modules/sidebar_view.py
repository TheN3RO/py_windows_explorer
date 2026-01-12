"""
Sidebar view widget for displaying quick access folders.
"""
import string
from pathlib import Path
from typing import Optional
from PyQt6.QtWidgets import (
    QTreeWidget, QTreeWidgetItem,
    QMenu, QMessageBox, QFileIconProvider
)
from PyQt6.QtCore import Qt, pyqtSignal, QFileInfo
from PyQt6.QtGui import QAction, QIcon

from src.config.settings import Settings


class SidebarView(QTreeWidget):
    """Sidebar widget for quick access to folders."""
    
    # Signals
    folder_selected = pyqtSignal(Path, str)  # path, pane ('left' or 'right')
    
    def __init__(self, settings: Settings, parent=None):
        super().__init__(parent)
        
        self.settings = settings
        self.icon_provider = QFileIconProvider()
        
        self.setObjectName("sidebar")
        
        # Configure widget
        self.setMaximumWidth(250)
        self.setMinimumWidth(180)
        self.setHeaderHidden(True)
        self.setIndentation(15)
        self.setAnimated(True)
        self.setRootIsDecorated(False)
        
        # Load custom expand/collapse icons
        assets_path = Path(__file__).parent.parent.parent / "assets" / "icon"
        self.icon_expanded = QIcon(str(assets_path / "angle-square-down.png"))
        self.icon_collapsed = QIcon(str(assets_path / "angle-square-right.png"))
        
        # Context menu
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
        
        # Double-click to open folder in left pane
        self.itemDoubleClicked.connect(self._on_item_double_clicked)
        
        # Create section items
        self.recent_section: Optional[QTreeWidgetItem] = None
        self.drives_section: Optional[QTreeWidgetItem] = None
        self.favorites_section: Optional[QTreeWidgetItem] = None
        
        # Connect expand/collapse to update icons
        self.itemExpanded.connect(self._on_item_expanded)
        self.itemCollapsed.connect(self._on_item_collapsed)
        
        self.refresh()
    
    def _on_item_expanded(self, item: QTreeWidgetItem) -> None:
        """Update icon when item is expanded."""
        if item.childCount() > 0 and item.parent() is None:  # Only for section items
            item.setIcon(0, self.icon_expanded)
    
    def _on_item_collapsed(self, item: QTreeWidgetItem) -> None:
        """Update icon when item is collapsed."""
        if item.childCount() > 0 and item.parent() is None:  # Only for section items
            item.setIcon(0, self.icon_collapsed)
    
    def keyPressEvent(self, event) -> None:
        """Handle key press events."""
        # If Ctrl is pressed with arrow keys, ignore to let it bubble up to main window for pane switching
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right):
                event.ignore()
                return
        
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            item = self.currentItem()
            if item and item.parent() is not None:  # Only for folder items, not section headers
                # Get the item's position and show context menu
                rect = self.visualItemRect(item)
                position = rect.center()
                self._show_context_menu(position)
                return
        
        super().keyPressEvent(event)
    
    def refresh(self) -> None:
        """Refresh the sidebar content."""
        # Clear tree
        self.clear()
        
        # Create Recent Folders section
        self.recent_section = QTreeWidgetItem(self, ["Recent Folders"])
        self.recent_section.setIcon(0, self.icon_expanded)
        font = self.recent_section.font(0)
        font.setBold(True)
        self.recent_section.setFont(0, font)
        
        # Add Recent Folders
        for folder_path in self.settings.get_recent_folders():
            path = Path(folder_path)
            if path.exists():
                item = QTreeWidgetItem(self.recent_section, [path.name])
                item.setIcon(0, self._get_folder_icon(path))
                item.setData(0, Qt.ItemDataRole.UserRole, str(path))
                item.setData(0, Qt.ItemDataRole.UserRole + 1, "recent")
                item.setToolTip(0, str(path))
        
        # Create This PC section
        self.drives_section = QTreeWidgetItem(self, ["This PC"])
        self.drives_section.setIcon(0, self.icon_expanded)
        font = self.drives_section.font(0)
        font.setBold(True)
        self.drives_section.setFont(0, font)
        
        # Add Drives
        for drive_letter in string.ascii_uppercase:
            drive_path = Path(f"{drive_letter}:/")
            if drive_path.exists():
                item = QTreeWidgetItem(self.drives_section, [f"{drive_letter}:"])
                item.setIcon(0, self._get_folder_icon(drive_path))
                item.setData(0, Qt.ItemDataRole.UserRole, str(drive_path))
                item.setData(0, Qt.ItemDataRole.UserRole + 1, "drive")
        
        # Add common folders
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
        
        # Create Favorites section
        self.favorites_section = QTreeWidgetItem(self, ["Favorites"])
        self.favorites_section.setIcon(0, self.icon_expanded)
        font = self.favorites_section.font(0)
        font.setBold(True)
        self.favorites_section.setFont(0, font)
        
        # Add Favorites
        for folder_path in self.settings.get_favorite_folders():
            path = Path(folder_path)
            if path.exists():
                item = QTreeWidgetItem(self.favorites_section, [path.name])
                item.setIcon(0, self._get_folder_icon(path))
                item.setData(0, Qt.ItemDataRole.UserRole, str(path))
                item.setData(0, Qt.ItemDataRole.UserRole + 1, "favorite")
                item.setToolTip(0, str(path))
        
        # Explicitly expand all sections
        if self.recent_section:
            self.expandItem(self.recent_section)
        if self.drives_section:
            self.expandItem(self.drives_section)
        if self.favorites_section:
            self.expandItem(self.favorites_section)
    
    def _get_folder_icon(self, path: Path) -> QIcon:
        """Get the system icon for a folder."""
        return self.icon_provider.icon(QFileInfo(str(path)))
    
    def _on_item_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle double-click on item."""
        # Don't open section headers
        if item.parent() is None:
            return
            
        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if path_str:
            path = Path(path_str)
            if path.exists():
                self.folder_selected.emit(path, 'left')
    
    def _show_context_menu(self, position) -> None:
        """Show context menu for items."""
        item = self.itemAt(position)
        if not item or item.parent() is None:  # Don't show menu for section headers
            return
        
        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if not path_str:
            return
        
        path = Path(path_str)
        item_type = item.data(0, Qt.ItemDataRole.UserRole + 1)
        
        menu = QMenu(self)
        
        # Open in left pane
        open_left = QAction("Open in Left Pane", self)
        open_left.triggered.connect(lambda: self.folder_selected.emit(path, 'left'))
        menu.addAction(open_left)
        
        # Open in right pane
        open_right = QAction("Open in Right Pane", self)
        open_right.triggered.connect(lambda: self.folder_selected.emit(path, 'right'))
        menu.addAction(open_right)
        
        menu.addSeparator()
        
        # Add/Remove from favorites
        if item_type == "favorite":
            remove_fav = QAction("Remove from Favorites", self)
            remove_fav.triggered.connect(lambda: self._remove_from_favorites(path))
            menu.addAction(remove_fav)
        elif item_type in ["recent", "drive"]:
            add_fav = QAction("Add to Favorites", self)
            add_fav.triggered.connect(lambda: self._add_to_favorites(path))
            menu.addAction(add_fav)
        
        # Clear recent folders
        if item_type == "recent":
            menu.addSeparator()
            clear_recent = QAction("Clear Recent Folders", self)
            clear_recent.triggered.connect(self._clear_recent)
            menu.addAction(clear_recent)
        
        menu.exec(self.viewport().mapToGlobal(position))
    
    def _add_to_favorites(self, path: Path) -> None:
        """Add folder to favorites."""
        if self.settings.add_favorite_folder(str(path)):
            self.settings.save()
            self.refresh()
        else:
            QMessageBox.information(self, "Already in Favorites", 
                                   f"{path.name} is already in your favorites.")
    
    def _remove_from_favorites(self, path: Path) -> None:
        """Remove folder from favorites."""
        if self.settings.remove_favorite_folder(str(path)):
            self.settings.save()
            self.refresh()
    
    def _clear_recent(self) -> None:
        """Clear recent folders."""
        reply = QMessageBox.question(
            self, "Clear Recent Folders",
            "Are you sure you want to clear all recent folders?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.settings.clear_recent_folders()
            self.settings.save()
            self.refresh()
