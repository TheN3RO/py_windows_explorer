"""
File list view widget for displaying files and directories.
"""
from pathlib import Path
from typing import List
from PyQt6.QtWidgets import (
    QTreeWidget, QTreeWidgetItem, QHeaderView, QMessageBox, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSignal, QFileInfo
from PyQt6.QtWidgets import QFileIconProvider

from src.core.file_manager import FileSystemItem, FileManager
from src.core.sorter import FileSorter, SortCriteria, SortOrder, GroupCriteria


class FileListView(QTreeWidget):
    """Tree widget for displaying files and directories."""
    
    # Signals
    item_double_clicked = pyqtSignal(Path)
    item_selected = pyqtSignal(Path)
    context_menu_requested = pyqtSignal(Path, object)  # path, QPoint
    go_up_requested = pyqtSignal()  # signal to go to parent directory
    
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("fileList")
        
        self.file_manager = FileManager()
        self.icon_provider = QFileIconProvider()
        self.current_items: List[FileSystemItem] = []
        self._renaming_item = None  # Track item being renamed
        self._original_name = None  # Store original name for comparison
        
        # Configure tree widget
        self.setColumnCount(4)
        self.setHeaderLabels(["Name", "Size", "Type", "Modified"])
        self.setRootIsDecorated(False)
        self.setAlternatingRowColors(True)
        self.setSortingEnabled(True)
        self.setSelectionMode(QTreeWidget.SelectionMode.ExtendedSelection)
        
        # Configure header
        header = self.header()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        # Enable context menu
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
        
        # Connect signals
        self.itemDoubleClicked.connect(self._on_item_double_clicked)
        self.itemSelectionChanged.connect(self._on_selection_changed)
    
    def keyPressEvent(self, event) -> None:
        """Handle key press events."""
        # If Ctrl is pressed with arrow keys
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right):
                # Let it bubble up to main window for pane switching
                super().keyPressEvent(event)
                return
            elif event.key() == Qt.Key.Key_Up:
                # Jump 5 items up with Ctrl+Up
                self._jump_selection(-5)
                event.accept()
                return
            elif event.key() == Qt.Key.Key_Down:
                # Jump 5 items down with Ctrl+Down
                self._jump_selection(5)
                event.accept()
                return
        
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            # Open selected item on Enter
            selected = self.selectedItems()
            if selected:
                path_str = selected[0].data(0, Qt.ItemDataRole.UserRole)
                if path_str:
                    self.item_double_clicked.emit(Path(path_str))
            event.accept()
        elif event.key() == Qt.Key.Key_Left:
            # Go to parent directory on Left arrow (without Ctrl)
            self.go_up_requested.emit()
            event.accept()
        elif event.key() == Qt.Key.Key_Right:
            # Open selected directory on Right arrow (only if it's a directory, without Ctrl)
            selected = self.selectedItems()
            if selected:
                path_str = selected[0].data(0, Qt.ItemDataRole.UserRole)
                if path_str:
                    path = Path(path_str)
                    if path.is_dir():
                        self.item_double_clicked.emit(path)
                        event.accept()
                        return
            # Let default behavior handle right arrow for navigation
            super().keyPressEvent(event)
        else:
            super().keyPressEvent(event)
    
    def _jump_selection(self, offset: int) -> None:
        """Jump selection by offset items."""
        current_item = self.currentItem()
        if not current_item:
            # If nothing selected, select first item
            if self.topLevelItemCount() > 0:
                self.setCurrentItem(self.topLevelItem(0))
            return
        
        # Get current index
        current_index = self.indexOfTopLevelItem(current_item)
        if current_index == -1:
            return
        
        # Calculate new index
        new_index = current_index + offset
        
        # Clamp to valid range
        max_index = self.topLevelItemCount() - 1
        new_index = max(0, min(new_index, max_index))
        
        # Set new selection
        new_item = self.topLevelItem(new_index)
        if new_item:
            self.setCurrentItem(new_item)
            self.scrollToItem(new_item)
    
    def set_path(self, path: Path) -> None:
        """Set the directory to display."""
        if self.file_manager.set_path(path):
            self.refresh()
    
    def refresh(self, restore_selection: bool = True) -> None:
        """Refresh the file list.
        
        Args:
            restore_selection: If True, restore previously selected item after refresh.
        """
        # Remember selected items before clearing
        selected_paths = []
        if restore_selection:
            selected_paths = self.get_selected_paths()
        
        self.clear()
        self.current_items = self.file_manager.get_items()
        
        # Sort items
        self.current_items = FileSorter.sort_items(
            self.current_items,
            SortCriteria.NAME,
            SortOrder.ASCENDING,
            folders_first=True
        )
        
        # Add items to tree
        for item in self.current_items:
            self._add_item_to_tree(item)
        
        # Restore selection if requested
        if restore_selection and selected_paths:
            self._restore_selection(selected_paths)
        elif self.topLevelItemCount() > 0:
            # Auto-select first item if no previous selection
            self.setCurrentItem(self.topLevelItem(0))
    
    def _add_item_to_tree(self, item: FileSystemItem) -> None:
        """Add a FileSystemItem to the tree widget."""
        tree_item = QTreeWidgetItem()
        
        # Get icon
        icon = self.icon_provider.icon(QFileInfo(str(item.path)))
        tree_item.setIcon(0, icon)
        
        # Set data
        tree_item.setText(0, item.name)
        tree_item.setText(1, self._format_size(item.size) if item.is_file else "")
        tree_item.setText(2, "Folder" if item.is_dir else item.extension.upper())
        tree_item.setText(3, item.modified_time.strftime("%Y-%m-%d %H:%M"))
        
        # Store path as user data
        tree_item.setData(0, Qt.ItemDataRole.UserRole, str(item.path))
        
        # Add to tree
        self.addTopLevelItem(tree_item)
    
    def _format_size(self, size: int) -> str:
        """Format file size for display."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"
    
    def _on_item_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle double-click on an item."""
        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if path_str:
            path = Path(path_str)
            self.item_double_clicked.emit(path)
    
    def _on_selection_changed(self) -> None:
        """Handle selection change."""
        selected = self.selectedItems()
        if selected:
            path_str = selected[0].data(0, Qt.ItemDataRole.UserRole)
            if path_str:
                self.item_selected.emit(Path(path_str))
    
    def _show_context_menu(self, position) -> None:
        """Show context menu for the selected item."""
        item = self.itemAt(position)
        if not item:
            return
        
        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if path_str:
            global_pos = self.viewport().mapToGlobal(position)
            self.context_menu_requested.emit(Path(path_str), global_pos)
    
    def get_selected_paths(self) -> List[Path]:
        """Get paths of all selected items."""
        paths = []
        for item in self.selectedItems():
            path_str = item.data(0, Qt.ItemDataRole.UserRole)
            if path_str:
                paths.append(Path(path_str))
        return paths
    
    def _restore_selection(self, paths: List[Path]) -> None:
        """Restore selection for the given paths.
        
        Args:
            paths: List of paths to select.
        """
        if not paths:
            return
        
        # Convert paths to strings for comparison
        path_strings = {str(p) for p in paths}
        items_to_select = []
        
        # Find items matching the paths
        for i in range(self.topLevelItemCount()):
            item = self.topLevelItem(i)
            path_str = item.data(0, Qt.ItemDataRole.UserRole)
            if path_str in path_strings:
                items_to_select.append(item)
        
        # Select found items
        if items_to_select:
            self.clearSelection()
            for item in items_to_select:
                item.setSelected(True)
            # Set focus to first selected item
            self.setCurrentItem(items_to_select[0])
            self.scrollToItem(items_to_select[0])
        else:
            # If no items found, select first item
            if self.topLevelItemCount() > 0:
                self.setCurrentItem(self.topLevelItem(0))
    
    def sort_by_criteria(self, criteria: SortCriteria, order: SortOrder) -> None:
        """Sort items by specified criteria."""
        self.current_items = FileSorter.sort_items(
            self.current_items,
            criteria,
            order,
            folders_first=True
        )
        self._rebuild_tree()
    
    def group_by_criteria(self, criteria: GroupCriteria) -> None:
        """Group items by specified criteria."""
        self.clear()
        
        if criteria == GroupCriteria.NONE:
            for item in self.current_items:
                self._add_item_to_tree(item)
        else:
            groups = FileSorter.group_items(self.current_items, criteria)
            
            for group_name, items in groups.items():
                # Add group header
                group_item = QTreeWidgetItem()
                group_item.setText(0, f"▼ {group_name} ({len(items)} items)")
                group_item.setExpanded(True)
                group_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
                self.addTopLevelItem(group_item)
                
                # Add items under group
                for item in items:
                    child = QTreeWidgetItem()
                    icon = self.icon_provider.icon(QFileInfo(str(item.path)))
                    child.setIcon(0, icon)
                    child.setText(0, item.name)
                    child.setText(1, self._format_size(item.size) if item.is_file else "")
                    child.setText(2, "Folder" if item.is_dir else item.extension.upper())
                    child.setText(3, item.modified_time.strftime("%Y-%m-%d %H:%M"))
                    child.setData(0, Qt.ItemDataRole.UserRole, str(item.path))
                    group_item.addChild(child)
    
    def _rebuild_tree(self) -> None:
        """Rebuild the tree with current items."""
        self.clear()
        for item in self.current_items:
            self._add_item_to_tree(item)
    
    def filter_by_name(self, pattern: str) -> None:
        """Filter items by name pattern."""
        if not pattern:
            self._rebuild_tree()
            return
        
        self.clear()
        pattern_lower = pattern.lower()
        
        for item in self.current_items:
            if pattern_lower in item.name.lower():
                self._add_item_to_tree(item)
    
    def start_rename_mode(self) -> None:
        """Start inline rename mode for the selected file (Windows-like behavior).
        
        Only works with single file selection. Opens inline editor with
        only the filename stem selected (extension not selected).
        """
        selected_items = self.selectedItems()
        
        if not selected_items or len(selected_items) != 1:
            return
        
        item = selected_items[0]
        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        
        if not path_str:
            return
        
        file_path = Path(path_str)
        
        # Store the item being renamed and original name
        self._renaming_item = item
        self._original_name = item.text(0)
        
        # Create a QLineEdit for editing
        edit = QLineEdit()
        edit.setText(item.text(0))
        
        # Select only the filename stem (not extension)
        stem_length = len(file_path.stem)
        edit.setSelection(0, stem_length)
        
        # Connect return pressed to save the rename
        edit.returnPressed.connect(lambda: self._finish_rename(item, edit))
        
        # Connect focus out to cancel
        edit.editingFinished.connect(lambda: self._cancel_rename(item, edit))
        
        # Set the widget
        self.setItemWidget(item, 0, edit)
        edit.setFocus()
    
    def _finish_rename(self, item: QTreeWidgetItem, edit: QLineEdit) -> None:
        """Finish the rename operation.
        
        Args:
            item: The item being renamed.
            edit: The line edit widget.
        """
        # Disconnect signals to prevent double-triggering
        try:
            edit.returnPressed.disconnect()
            edit.editingFinished.disconnect()
        except:
            pass
        
        # Get the new name
        new_name = edit.text().strip()
        
        # Remove the editor widget
        self.setItemWidget(item, 0, None)
        
        # Get the old path
        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if not path_str:
            return
        
        old_path = Path(path_str)
        old_name = self._original_name or old_path.name
        
        # Reset original name
        self._original_name = None
        self._renaming_item = None
        
        # If name didn't change, do nothing
        if new_name == old_name or not new_name:
            return
        
        # Validate new name
        if '/' in new_name or '\\\\' in new_name:
            QMessageBox.warning(
                self,
                "Invalid Name",
                "The filename contains invalid characters."
            )
            return
        
        # Check if file with new name already exists
        new_path = old_path.parent / new_name
        if new_path.exists():
            QMessageBox.warning(
                self,
                "File Exists",
                f"A file named '{new_name}' already exists."
            )
            return
        
        # Perform the rename
        try:
            old_path.rename(new_path)
            # Update the stored path
            item.setData(0, Qt.ItemDataRole.UserRole, str(new_path))
            # Update the displayed name
            item.setText(0, new_name)
            # Refresh to update the list and maintain selection
            self.refresh(restore_selection=False)
            self._restore_selection([new_path])
            
            # Show success in status bar
            if self.parent():
                window = self.window()
                if hasattr(window, 'status_bar'):
                    window.status_bar.showMessage(f"Renamed to '{new_name}'")
        except Exception as e:
            QMessageBox.critical(
                self,
                "Rename Failed",
                f"Failed to rename file: {str(e)}"
            )
    
    def _cancel_rename(self, item: QTreeWidgetItem, edit: QLineEdit) -> None:
        """Cancel the rename operation.
        
        Args:
            item: The item being renamed.
            edit: The line edit widget.
        """
        # Check if we're still in rename mode
        if self._renaming_item is None:
            return
        
        # Disconnect signals to prevent issues
        try:
            edit.returnPressed.disconnect()
            edit.editingFinished.disconnect()
        except:
            pass
        
        # Only cancel if the widget still exists
        try:
            if self.itemWidget(item, 0) == edit:
                self.setItemWidget(item, 0, None)
        except RuntimeError:
            # Item has been deleted, ignore
            pass
        
        self._original_name = None
        self._renaming_item = None
