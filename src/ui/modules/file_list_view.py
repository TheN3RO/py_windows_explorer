"""
File list view widget for displaying files and directories.
"""

from pathlib import Path

from PyQt6.QtCore import QFileInfo, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFileIconProvider,
    QHeaderView,
    QLineEdit,
    QMessageBox,
    QTreeWidget,
    QTreeWidgetItem,
)

from src.core.file_manager import FileManager, FileSystemItem
from src.core.sorter import FileSorter, GroupCriteria, SortCriteria, SortOrder


class FileListView(QTreeWidget):
    """
    Tree widget for displaying files and directories with sorting and grouping.

    Provides navigation and selection signals, inline rename support, and
    filtering for the active file list.

    Attributes:
        file_manager: File manager used to resolve and load items
        icon_provider: Icon provider for system file icons
        current_items: Current list of file system items in the view
        _renaming_item: Item currently in rename mode
        _original_name: Original name of the item being renamed
    """

    item_double_clicked = pyqtSignal(Path)
    item_selected = pyqtSignal(Path)
    context_menu_requested = pyqtSignal(Path, object)
    go_up_requested = pyqtSignal()

    def __init__(self, parent=None):
        """
        Initialize the file list view and configure view behavior.

        Args:
            parent: Optional parent widget

        Returns:
            None
        """
        super().__init__(parent)

        self.setObjectName("fileList")

        self.file_manager = FileManager()
        self.icon_provider = QFileIconProvider()
        self.current_items: list[FileSystemItem] = []
        self._renaming_item = None
        self._original_name = None

        self.setColumnCount(4)
        self.setHeaderLabels(["Name", "Size", "Type", "Modified"])
        self.setRootIsDecorated(False)
        self.setAlternatingRowColors(True)
        self.setSortingEnabled(True)
        self.setSelectionMode(QTreeWidget.SelectionMode.ExtendedSelection)

        header = self.header()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

        self.itemDoubleClicked.connect(self._on_item_double_clicked)
        self.itemSelectionChanged.connect(self._on_selection_changed)

    def keyPressEvent(self, event) -> None:
        """
        Handle key press events for navigation and selection behavior.

        Args:
            event: Key event dispatched by Qt

        Returns:
            None
        """
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right):
                super().keyPressEvent(event)
                return
            elif event.key() == Qt.Key.Key_Up:
                self._jump_selection(-5)
                event.accept()
                return
            elif event.key() == Qt.Key.Key_Down:
                self._jump_selection(5)
                event.accept()
                return

        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            selected = self.selectedItems()
            if selected:
                path_str = selected[0].data(0, Qt.ItemDataRole.UserRole)
                if path_str:
                    self.item_double_clicked.emit(Path(path_str))
            event.accept()
        elif event.key() == Qt.Key.Key_Left:
            self.go_up_requested.emit()
            event.accept()
        elif event.key() == Qt.Key.Key_Right:
            selected = self.selectedItems()
            if selected:
                path_str = selected[0].data(0, Qt.ItemDataRole.UserRole)
                if path_str:
                    path = Path(path_str)
                    if path.is_dir():
                        self.item_double_clicked.emit(path)
                        event.accept()
                        return
            super().keyPressEvent(event)
        else:
            super().keyPressEvent(event)

    def _jump_selection(self, offset: int) -> None:
        """
        Jump the current selection by a fixed offset.

        Args:
            offset: Number of rows to move selection by

        Returns:
            None
        """
        current_item = self.currentItem()
        if not current_item:
            if self.topLevelItemCount() > 0:
                self.setCurrentItem(self.topLevelItem(0))
            return
        current_index = self.indexOfTopLevelItem(current_item)
        if current_index == -1:
            return
        new_index = current_index + offset
        max_index = self.topLevelItemCount() - 1
        new_index = max(0, min(new_index, max_index))
        new_item = self.topLevelItem(new_index)
        if new_item:
            self.setCurrentItem(new_item)
            self.scrollToItem(new_item)

    def set_path(self, path: Path) -> None:
        """
        Set the directory to display in the list view.

        Args:
            path: Directory path to display

        Returns:
            None
        """
        if self.file_manager.set_path(path):
            self.refresh()

    def refresh(self, restore_selection: bool = True) -> None:
        """
        Refresh the file list from the current directory.

        Args:
            restore_selection: Whether to restore the previous selection

        Returns:
            None
        """
        selected_paths = []
        if restore_selection:
            selected_paths = self.get_selected_paths()

        self.clear()
        self.current_items = self.file_manager.get_items()

        self.current_items = FileSorter.sort_items(
            self.current_items, SortCriteria.NAME, SortOrder.ASCENDING, folders_first=True
        )
        for item in self.current_items:
            self._add_item_to_tree(item)
        if restore_selection and selected_paths:
            self._restore_selection(selected_paths)
        elif self.topLevelItemCount() > 0:
            self.setCurrentItem(self.topLevelItem(0))

    def _add_item_to_tree(self, item: FileSystemItem) -> None:
        """
        Add a file system item row to the tree widget.

        Args:
            item: File system item to render

        Returns:
            None
        """
        tree_item = QTreeWidgetItem()
        icon = self.icon_provider.icon(QFileInfo(str(item.path)))
        tree_item.setIcon(0, icon)
        tree_item.setText(0, item.name)
        tree_item.setText(1, self._format_size(item.size) if item.is_file else "")
        tree_item.setText(2, "Folder" if item.is_dir else item.extension.upper())
        tree_item.setText(3, item.modified_time.strftime("%Y-%m-%d %H:%M"))
        tree_item.setData(0, Qt.ItemDataRole.UserRole, str(item.path))
        self.addTopLevelItem(tree_item)

    def _format_size(self, size: int) -> str:
        """
        Format a file size for display in the list view.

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

    def _on_item_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """
        Handle double-click on an item to open it.

        Args:
            item: Item that was double-clicked
            column: Column index that received the click

        Returns:
            None
        """
        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if path_str:
            path = Path(path_str)
            self.item_double_clicked.emit(path)

    def _on_selection_changed(self) -> None:
        """
        Handle selection change events to emit the selected path.

        Args:
            None

        Returns:
            None
        """
        selected = self.selectedItems()
        if selected:
            path_str = selected[0].data(0, Qt.ItemDataRole.UserRole)
            if path_str:
                self.item_selected.emit(Path(path_str))

    def _show_context_menu(self, position) -> None:
        """
        Emit the context menu request for the item under the cursor.

        Args:
            position: Position within the viewport

        Returns:
            None
        """
        item = self.itemAt(position)
        if not item:
            return

        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if path_str:
            global_pos = self.viewport().mapToGlobal(position)
            self.context_menu_requested.emit(Path(path_str), global_pos)

    def get_selected_paths(self) -> list[Path]:
        """
        Get paths of all selected items.

        Args:
            None

        Returns:
            List of selected paths
        """
        paths = []
        for item in self.selectedItems():
            path_str = item.data(0, Qt.ItemDataRole.UserRole)
            if path_str:
                paths.append(Path(path_str))
        return paths

    def _restore_selection(self, paths: list[Path]) -> None:
        """
        Restore selection state for the provided paths.

        Args:
            paths: List of paths to select

        Returns:
            None
        """
        if not paths:
            return
        path_strings = {str(p) for p in paths}
        items_to_select = []
        for i in range(self.topLevelItemCount()):
            item = self.topLevelItem(i)
            path_str = item.data(0, Qt.ItemDataRole.UserRole)
            if path_str in path_strings:
                items_to_select.append(item)
        if items_to_select:
            self.clearSelection()
            for item in items_to_select:
                item.setSelected(True)
            self.setCurrentItem(items_to_select[0])
            self.scrollToItem(items_to_select[0])
        else:
            if self.topLevelItemCount() > 0:
                self.setCurrentItem(self.topLevelItem(0))

    def sort_by_criteria(self, criteria: SortCriteria, order: SortOrder) -> None:
        """
        Sort items using the provided criteria and order.

        Args:
            criteria: Sorting criteria to apply
            order: Sort order direction

        Returns:
            None
        """
        self.current_items = FileSorter.sort_items(
            self.current_items, criteria, order, folders_first=True
        )
        self._rebuild_tree()

    def group_by_criteria(self, criteria: GroupCriteria) -> None:
        """
        Group items by the specified grouping criteria.

        Args:
            criteria: Grouping criteria to apply

        Returns:
            None
        """
        self.clear()

        if criteria == GroupCriteria.NONE:
            for item in self.current_items:
                self._add_item_to_tree(item)
        else:
            groups = FileSorter.group_items(self.current_items, criteria)

            for group_name, items in groups.items():
                group_item = QTreeWidgetItem()
                group_item.setText(0, f"▼ {group_name} ({len(items)} items)")
                group_item.setExpanded(True)
                group_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
                self.addTopLevelItem(group_item)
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
        """
        Rebuild the tree from the current item list.

        Args:
            None

        Returns:
            None
        """
        self.clear()
        for item in self.current_items:
            self._add_item_to_tree(item)

    def filter_by_name(self, pattern: str) -> None:
        """
        Filter items by a case-insensitive name pattern.

        Args:
            pattern: Substring pattern to match

        Returns:
            None
        """
        if not pattern:
            self._rebuild_tree()
            return

        self.clear()
        pattern_lower = pattern.lower()

        for item in self.current_items:
            if pattern_lower in item.name.lower():
                self._add_item_to_tree(item)

    def start_rename_mode(self) -> None:
        """
        Start inline rename mode for the selected file or directory.

        Selects only the name stem to match Windows-like rename behavior.

        Args:
            None

        Returns:
            None
        """
        selected_items = self.selectedItems()

        if not selected_items or len(selected_items) != 1:
            return

        item = selected_items[0]
        path_str = item.data(0, Qt.ItemDataRole.UserRole)

        if not path_str:
            return

        file_path = Path(path_str)

        self._renaming_item = item
        self._original_name = item.text(0)
        edit = QLineEdit()
        edit.setText(item.text(0))
        stem_length = len(file_path.stem)
        edit.setSelection(0, stem_length)
        edit.returnPressed.connect(lambda: self._finish_rename(item, edit))
        edit.editingFinished.connect(lambda: self._cancel_rename(item, edit))
        self.setItemWidget(item, 0, edit)
        edit.setFocus()

    def _finish_rename(self, item: QTreeWidgetItem, edit: QLineEdit) -> None:
        """
        Complete the rename operation and update the view state.

        Args:
            item: Tree item being renamed
            edit: Line edit used for the rename input

        Returns:
            None
        """
        try:
            edit.returnPressed.disconnect()
            edit.editingFinished.disconnect()
        except Exception:
            pass
        new_name = edit.text().strip()
        self.setItemWidget(item, 0, None)
        path_str = item.data(0, Qt.ItemDataRole.UserRole)
        if not path_str:
            return

        old_path = Path(path_str)
        old_name = self._original_name or old_path.name

        self._original_name = None
        self._renaming_item = None
        if new_name == old_name or not new_name:
            return
        if "/" in new_name or "\\\\" in new_name:
            QMessageBox.warning(self, "Invalid Name", "The filename contains invalid characters.")
            return
        new_path = old_path.parent / new_name
        if new_path.exists():
            QMessageBox.warning(self, "File Exists", f"A file named '{new_name}' already exists.")
            return
        try:
            old_path.rename(new_path)
            item.setData(0, Qt.ItemDataRole.UserRole, str(new_path))
            item.setText(0, new_name)
            self.refresh(restore_selection=False)
            self._restore_selection([new_path])
            if self.parent():
                window = self.window()
                if hasattr(window, "status_bar"):
                    window.status_bar.showMessage(f"Renamed to '{new_name}'")
        except Exception as e:
            QMessageBox.critical(self, "Rename Failed", f"Failed to rename file: {str(e)}")

    def _cancel_rename(self, item: QTreeWidgetItem, edit: QLineEdit) -> None:
        """
        Cancel the rename operation and restore view state.

        Args:
            item: Tree item that was being renamed
            edit: Line edit widget used for the rename input

        Returns:
            None
        """
        if self._renaming_item is None:
            return
        try:
            edit.returnPressed.disconnect()
            edit.editingFinished.disconnect()
        except Exception:
            pass
        try:
            if self.itemWidget(item, 0) == edit:
                self.setItemWidget(item, 0, None)
        except RuntimeError:
            pass

        self._original_name = None
        self._renaming_item = None
