"""Toolbar view for navigation and search functionality."""
from pathlib import Path
from PyQt6.QtWidgets import (
    QToolBar, QWidget, QPushButton, QLabel, 
    QLineEdit, QComboBox, QHBoxLayout, QInputDialog, QMenu
)
from PyQt6.QtGui import QIcon, QShortcut, QKeySequence, QAction
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, pyqtSignal, QSize, Qt
from src.core.sorter import SortCriteria, SortOrder, GroupCriteria


class ToolbarView(QToolBar):
    """Custom toolbar with navigation and search functionality."""
    
    # Signals
    back_clicked = pyqtSignal()
    forward_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__("Navigation Toolbar", parent)
        self.parent_window = parent
        self.setMovable(False)
        self.setIconSize(QSize(16, 16))
        self.setFixedHeight(40)
        
        # ======== Widgets ========
        self.btn_back = None
        self.btn_forward = None
        self.hideout_panel = None
        self.hideout_panel_animation = None
        # Hideout actions
        self.btn_cut = None
        self.btn_copy = None
        self.btn_paste = None
        self.btn_delete = None
        self.btn_rename = None
        # Always visible buttons
        self.actions_panel = None
        self.btn_add_new = None
        self.btn_refresh = None
        # Search/filter panel
        self.search_toggle_btn = None
        self.search_panel = None
        self.search_panel_animation = None
        self.search_bar = None
        self.sort_combo = None
        self.group_combo = None
        # ======== Widgets ========
        
        self._setup_toolbar()

    def _setup_toolbar(self) -> None:
        """Setup toolbar widgets."""
        # Back button with icon
        self.btn_back = QPushButton()
        back_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "arrow-small-left.png"
        self.btn_back.setIcon(QIcon(str(back_icon_path)))
        self.btn_back.setIconSize(QSize(16, 16))
        self.btn_back.setFixedSize(QSize(26, 26))
        self.btn_back.setToolTip("Go back (Alt+Left)")
        self.btn_back.setEnabled(False)
        self.btn_back.setFlat(True)
        self.btn_back.clicked.connect(self._on_back_clicked)
        self.addWidget(self.btn_back)
        
        # Forward button with icon
        self.btn_forward = QPushButton()
        forward_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "arrow-small-right.png"
        self.btn_forward.setIcon(QIcon(str(forward_icon_path)))
        self.btn_forward.setIconSize(QSize(16, 16))
        self.btn_forward.setFixedSize(QSize(26, 26))
        self.btn_forward.setToolTip("Go forward (Alt+Right)")
        self.btn_forward.setEnabled(False)
        self.btn_forward.setFlat(True)
        self.btn_forward.clicked.connect(self._on_forward_clicked)
        self.addWidget(self.btn_forward)
        
		# Separator
        separator = QLabel()
        separator.setObjectName("toolbar-separator")
        self.addWidget(separator)
        
		# Hideout actions panel
        self._create_hideout_actions_panel()
        self.addWidget(self.hideout_panel)
        
		# Always visible buttons
        self._create_actions_panel()
        self.addWidget(self.actions_panel)

		# Separator
        separator = QLabel()
        separator.setObjectName("toolbar-separator")
        self.addWidget(separator)

        # Search/filter toggle button
        self.search_toggle_btn = QPushButton()
        filter_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "filter.png"
        self.search_toggle_btn.setIcon(QIcon(str(filter_icon_path)))
        self.search_toggle_btn.setIconSize(QSize(14, 14))
        self.search_toggle_btn.setFixedSize(QSize(24, 24))
        self.search_toggle_btn.setFlat(True)
        self.search_toggle_btn.setToolTip("Show Search/Filter Options")
        self.search_toggle_btn.setCheckable(True)
        self.search_toggle_btn.toggled.connect(self.toggle_search_panel)
        self.addWidget(self.search_toggle_btn)
        
        # Create search panel
        self._create_search_panel()
        self.addWidget(self.search_panel)
        
        # Setup keyboard shortcuts
        self._setup_shortcuts()
    
    def _create_hideout_actions_panel(self) -> None:
        """Create hideout actions panel with cut, copy, paste, delete, and rename buttons.
        
        These actions are hidden by default and only visible when there is a selection 
        in the file list.
        """
        self.hideout_panel = QWidget()
        hideout_layout = QHBoxLayout(self.hideout_panel)
        hideout_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_cut = QPushButton()
        cut_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "cut.png"
        self.btn_cut.setIcon(QIcon(str(cut_icon_path)))
        self.btn_cut.setIconSize(QSize(14, 14))
        self.btn_cut.setFixedSize(QSize(24, 24))
        self.btn_cut.setFlat(True)
        self.btn_cut.setToolTip("Cut (Ctrl+X)")
        self.btn_cut.clicked.connect(self._on_cut_clicked)
        hideout_layout.addWidget(self.btn_cut)
        
        self.btn_copy = QPushButton()
        copy_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "copy.png"
        self.btn_copy.setIcon(QIcon(str(copy_icon_path)))
        self.btn_copy.setIconSize(QSize(14, 14))
        self.btn_copy.setFixedSize(QSize(24, 24))
        self.btn_copy.setFlat(True)
        self.btn_copy.setToolTip("Copy (Ctrl+C)")
        self.btn_copy.clicked.connect(self._on_copy_clicked)
        hideout_layout.addWidget(self.btn_copy)
        
        self.btn_paste = QPushButton()
        paste_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "paste.png"
        self.btn_paste.setIcon(QIcon(str(paste_icon_path)))
        self.btn_paste.setIconSize(QSize(14, 14))
        self.btn_paste.setFixedSize(QSize(24, 24))
        self.btn_paste.setFlat(True)
        self.btn_paste.setToolTip("Paste (Ctrl+V)")
        self.btn_paste.clicked.connect(self._on_paste_clicked)
        hideout_layout.addWidget(self.btn_paste)
        
        self.btn_delete = QPushButton()
        delete_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "delete.png"
        self.btn_delete.setIcon(QIcon(str(delete_icon_path)))
        self.btn_delete.setIconSize(QSize(14, 14))
        self.btn_delete.setFixedSize(QSize(24, 24))
        self.btn_delete.setFlat(True)
        self.btn_delete.setToolTip("Delete (Del)")
        self.btn_delete.clicked.connect(self._on_delete_clicked)
        hideout_layout.addWidget(self.btn_delete)
        
        self.btn_rename = QPushButton()
        rename_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "rename.png"
        self.btn_rename.setIcon(QIcon(str(rename_icon_path)))
        self.btn_rename.setIconSize(QSize(14, 14))
        self.btn_rename.setFixedSize(QSize(24, 24))
        self.btn_rename.setFlat(True)
        self.btn_rename.setToolTip("Rename (F2)")
        self.btn_rename.clicked.connect(self._on_rename_clicked)
        hideout_layout.addWidget(self.btn_rename)
        
		# Separator
        separator = QLabel()
        separator.setObjectName("toolbar-separator")
        hideout_layout.addWidget(separator)
        
        # Animation for showing/hiding
        self.hideout_panel.setMaximumWidth(0)  # Start hidden
        self.hideout_panel_animation = QPropertyAnimation(self.hideout_panel, b"maximumWidth")
        self.hideout_panel_animation.setDuration(150)
        self.hideout_panel_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        
    def _create_actions_panel(self) -> None:
        """Create always visible actions panel with add new and refresh buttons."""
        self.actions_panel = QWidget()
        actions_layout = QHBoxLayout(self.actions_panel)
        actions_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_add_new = QPushButton()
        add_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "folder-plus-circle.png"
        self.btn_add_new.setIcon(QIcon(str(add_icon_path)))
        self.btn_add_new.setIconSize(QSize(14, 14))
        self.btn_add_new.setFixedSize(QSize(24, 24))
        self.btn_add_new.setFlat(True)
        self.btn_add_new.setToolTip("Add New Item (Ctrl+N)")
        self.btn_add_new.clicked.connect(self._on_create_new_clicked)
        actions_layout.addWidget(self.btn_add_new)
        
        self.btn_refresh = QPushButton()
        refresh_icon_path = Path(__file__).parent.parent.parent / "assets" / "icon" / "refresh.png"
        self.btn_refresh.setIcon(QIcon(str(refresh_icon_path)))
        self.btn_refresh.setIconSize(QSize(14, 14))
        self.btn_refresh.setFixedSize(QSize(24, 24))
        self.btn_refresh.setFlat(True)
        self.btn_refresh.setToolTip("Refresh (F5)")
        self.btn_refresh.clicked.connect(self._on_refresh_clicked)
        actions_layout.addWidget(self.btn_refresh)

    def _create_search_panel(self) -> None:
        """Create the search/filter panel."""
        self.search_panel = QWidget()
        self.search_panel.setMaximumWidth(0)  # Start collapsed
        search_layout = QHBoxLayout(self.search_panel)
        search_layout.setContentsMargins(5, 5, 5, 5)
        
        # Search controls
        search_layout.addWidget(QLabel("Search:"))
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Filter by name...")
        self.search_bar.textChanged.connect(self.on_search_changed)
        search_layout.addWidget(self.search_bar)
        
        search_layout.addWidget(QLabel("Sort:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Name", "Size", "Modified Date", "Created Date", "Extension", "Type"
        ])
        self.sort_combo.currentIndexChanged.connect(self.on_sort_changed)
        search_layout.addWidget(self.sort_combo)
        
        search_layout.addWidget(QLabel("Group:"))
        self.group_combo = QComboBox()
        self.group_combo.addItems([
            "None", "Type", "Extension", "Modified Date", "Size"
        ])
        self.group_combo.currentIndexChanged.connect(self.on_group_changed)
        search_layout.addWidget(self.group_combo)
        
        # Animation for showing/hiding
        self.search_panel_animation = QPropertyAnimation(self.search_panel, b"maximumWidth")
        self.search_panel_animation.setDuration(200)
        self.search_panel_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
    
    def _setup_shortcuts(self) -> None:
        """Setup keyboard shortcuts for toolbar actions."""
        if not self.parent_window:
            return
        
        # Cut - Ctrl+X
        cut_shortcut = QShortcut(QKeySequence.StandardKey.Cut, self.parent_window)
        cut_shortcut.activated.connect(self._on_cut_clicked)
        
        # Copy - Ctrl+C
        copy_shortcut = QShortcut(QKeySequence.StandardKey.Copy, self.parent_window)
        copy_shortcut.activated.connect(self._on_copy_clicked)
        
        # Paste - Ctrl+V
        paste_shortcut = QShortcut(QKeySequence.StandardKey.Paste, self.parent_window)
        paste_shortcut.activated.connect(self._on_paste_clicked)
        
        # Delete - Del
        delete_shortcut = QShortcut(QKeySequence.StandardKey.Delete, self.parent_window)
        delete_shortcut.activated.connect(self._on_delete_clicked)
        
        # Rename - F2
        rename_shortcut = QShortcut(QKeySequence("F2"), self.parent_window)
        rename_shortcut.activated.connect(self._on_rename_clicked)
        
        # Refresh - F5
        refresh_shortcut = QShortcut(QKeySequence("F5"), self.parent_window)
        refresh_shortcut.activated.connect(self._on_refresh_clicked)
        
        # Add New - Ctrl+N
        new_shortcut = QShortcut(QKeySequence.StandardKey.New, self.parent_window)
        new_shortcut.activated.connect(self._on_create_new_clicked)
    
    def toggle_search_panel(self, checked: bool) -> None:
        """Toggle the visibility of the search panel with animation."""
        if checked:
            # Calculate available width
            available_width = self._calculate_available_width()
            target_width = min(600, available_width)
            
            self.search_panel_animation.setStartValue(0)
            self.search_panel_animation.setEndValue(target_width)
            self.search_panel_animation.start()
        else:
            current_width = self.search_panel.maximumWidth()
            self.search_panel_animation.setStartValue(current_width)
            self.search_panel_animation.setEndValue(0)
            self.search_panel_animation.start()
    
    def _calculate_available_width(self) -> int:
        """Calculate available width for the search panel."""
        if not self.parent_window:
            return 600
        
        # Get toolbar width
        toolbar_width = self.width()
        
        # Calculate used width (approximate)
        used_width = 0
        used_width += 26 * 2  # back and forward buttons
        used_width += 10  # separators
        used_width += 140 if self.hideout_panel.maximumWidth() > 0 else 0  # hideout panel
        used_width += 60  # actions panel (add new + refresh)
        used_width += 24  # search toggle button
        used_width += 40  # margins and spacing
        
        # Calculate available width
        available_width = toolbar_width - used_width
        
        # Ensure minimum width
        return max(300, available_width)
    
    def _on_back_clicked(self) -> None:
        """Handle back button click."""
        if self.parent_window and hasattr(self.parent_window, 'navigation_handler'):
            self.parent_window.navigation_handler.go_back()
        self.back_clicked.emit()
    
    def _on_forward_clicked(self) -> None:
        """Handle forward button click."""
        if self.parent_window and hasattr(self.parent_window, 'navigation_handler'):
            self.parent_window.navigation_handler.go_forward()
        self.forward_clicked.emit()
    
    def on_search_changed(self, text: str) -> None:
        """Handle search text change."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        file_list = self.parent_window.pane_manager.get_active_file_list()
        file_list.filter_by_name(text)
    
    def on_sort_changed(self, index: int) -> None:
        """Handle sort criteria change."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        criteria_map = {
            0: SortCriteria.NAME,
            1: SortCriteria.SIZE,
            2: SortCriteria.MODIFIED_DATE,
            3: SortCriteria.CREATED_DATE,
            4: SortCriteria.EXTENSION,
            5: SortCriteria.TYPE,
        }
        criteria = criteria_map.get(index, SortCriteria.NAME)
        file_list = self.parent_window.pane_manager.get_active_file_list()
        file_list.sort_by_criteria(criteria, SortOrder.ASCENDING)
    
    def on_group_changed(self, index: int) -> None:
        """Handle group criteria change."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        criteria_map = {
            0: GroupCriteria.NONE,
            1: GroupCriteria.TYPE,
            2: GroupCriteria.EXTENSION,
            3: GroupCriteria.MODIFIED_DATE,
            4: GroupCriteria.SIZE,
        }
        criteria = criteria_map.get(index, GroupCriteria.NONE)
        file_list = self.parent_window.pane_manager.get_active_file_list()
        file_list.group_by_criteria(criteria)
    
    def update_actions_visibility(self, has_selection: bool) -> None:
        """Show or hide action buttons based on file list selection."""
        # Check if clipboard has files
        has_clipboard = False
        if self.parent_window and hasattr(self.parent_window, 'shell_ops'):
            has_clipboard = self.parent_window.shell_ops.check_clipboard_has_files()
        
        # Show if there's selection OR clipboard has files
        should_show = has_selection or has_clipboard
        
        if should_show:
            if self.hideout_panel.maximumWidth() == 0:
                self.hideout_panel_animation.setStartValue(0)
                self.hideout_panel_animation.setEndValue(140)
                self.hideout_panel_animation.start()
        else:
            if self.hideout_panel.maximumWidth() > 0:
                self.hideout_panel_animation.setStartValue(140)
                self.hideout_panel_animation.setEndValue(0)
                self.hideout_panel_animation.start()
    
    def _on_cut_clicked(self) -> None:
        """Handle cut button click."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        file_list = self.parent_window.pane_manager.get_active_file_list()
        selected_items = file_list.get_selected_paths()
        
        if selected_items and hasattr(self.parent_window, 'shell_ops'):
            self.parent_window.shell_ops.cut_to_clipboard(selected_items)
            self.parent_window.status_bar.showMessage(f"Cut {len(selected_items)} item(s)")
            # Update visibility to keep panel shown
            self.update_actions_visibility(len(selected_items) > 0)
    
    def _on_copy_clicked(self) -> None:
        """Handle copy button click."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        file_list = self.parent_window.pane_manager.get_active_file_list()
        selected_items = file_list.get_selected_paths()
        
        if selected_items and hasattr(self.parent_window, 'shell_ops'):
            self.parent_window.shell_ops.copy_to_clipboard(selected_items)
            self.parent_window.status_bar.showMessage(f"Copied {len(selected_items)} item(s)")
            # Update visibility to keep panel shown
            self.update_actions_visibility(len(selected_items) > 0)
    
    def _on_paste_clicked(self) -> None:
        """Handle paste button click."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        pane = self.parent_window.pane_manager.active_pane
        current_path = self.parent_window.pane_manager.get_current_path(pane)
        
        if hasattr(self.parent_window, 'shell_ops'):
            success = self.parent_window.shell_ops.paste_from_clipboard(current_path)
            if success:
                self.parent_window.status_bar.showMessage("Pasted successfully")
                self.parent_window.pane_manager.refresh_all()
            else:
                self.parent_window.status_bar.showMessage("Paste failed or clipboard is empty")
    
    def _on_delete_clicked(self) -> None:
        """Handle delete button click."""
        if not self.parent_window or not hasattr(self.parent_window, 'context_menu_handler'):
            return
        
        file_list = self.parent_window.pane_manager.get_active_file_list()
        selected_items = file_list.get_selected_paths()
        
        if selected_items:
            # Use the context menu handler's delete functionality
            for item in selected_items:
                self.parent_window.context_menu_handler.delete_item(item)
    
    def _on_rename_clicked(self) -> None:
        """Handle rename button click."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        file_list = self.parent_window.pane_manager.get_active_file_list()
        selected_items = file_list.get_selected_paths()
        
        if len(selected_items) == 1:
            # Trigger inline rename in the file list
            file_list.start_rename_mode()
        elif len(selected_items) == 0:
            self.parent_window.status_bar.showMessage("No file selected")
        else:
            self.parent_window.status_bar.showMessage("Can only rename one file at a time")

    def _on_create_new_clicked(self) -> None:
        """Handle create new item button click."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        # Create a menu to choose between folder and file
        menu = QMenu(self.parent_window)
        
        new_folder_action = QAction("New Folder", self.parent_window)
        new_folder_action.triggered.connect(self._create_new_folder)
        menu.addAction(new_folder_action)
        
        new_file_action = QAction("New File", self.parent_window)
        new_file_action.triggered.connect(self._create_new_file)
        menu.addAction(new_file_action)
        
        # Show menu at button position
        menu.exec(self.btn_add_new.mapToGlobal(self.btn_add_new.rect().bottomLeft()))
    
    def _create_new_folder(self) -> None:
        """Create a new folder in the current directory."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        pane = self.parent_window.pane_manager.active_pane
        current_path = self.parent_window.pane_manager.get_current_path(pane)
        
        # Prompt for folder name
        folder_name, ok = QInputDialog.getText(
            self.parent_window,
            "New Folder",
            "Enter folder name:",
            QLineEdit.EchoMode.Normal,
            "New Folder"
        )
        
        if ok and folder_name:
            try:
                new_folder_path = current_path / folder_name
                new_folder_path.mkdir(parents=True, exist_ok=False)
                self.parent_window.status_bar.showMessage(f"Created folder: {folder_name}")
                # Refresh and select the new folder
                file_list = self.parent_window.pane_manager.get_active_file_list()
                file_list.refresh(restore_selection=False)
                # Select the newly created folder
                self._select_item_by_path(file_list, new_folder_path)
            except FileExistsError:
                self.parent_window.status_bar.showMessage(f"Folder '{folder_name}' already exists")
            except Exception as e:
                self.parent_window.status_bar.showMessage(f"Failed to create folder: {str(e)}")
    
    def _create_new_file(self) -> None:
        """Create a new file in the current directory."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        pane = self.parent_window.pane_manager.active_pane
        current_path = self.parent_window.pane_manager.get_current_path(pane)
        
        # Prompt for file name
        file_name, ok = QInputDialog.getText(
            self.parent_window,
            "New File",
            "Enter file name:",
            QLineEdit.EchoMode.Normal,
            "new_file.txt"
        )
        
        if ok and file_name:
            try:
                new_file_path = current_path / file_name
                new_file_path.touch(exist_ok=False)
                self.parent_window.status_bar.showMessage(f"Created file: {file_name}")
                # Refresh and select the new file
                file_list = self.parent_window.pane_manager.get_active_file_list()
                file_list.refresh(restore_selection=False)
                # Select the newly created file
                self._select_item_by_path(file_list, new_file_path)
            except FileExistsError:
                self.parent_window.status_bar.showMessage(f"File '{file_name}' already exists")
            except Exception as e:
                self.parent_window.status_bar.showMessage(f"Failed to create file: {str(e)}")

    def _on_refresh_clicked(self) -> None:
        """Handle refresh button click."""
        if not self.parent_window or not hasattr(self.parent_window, 'pane_manager'):
            return
        
        # Refresh the active pane (preserves selection)
        self.parent_window.pane_manager.refresh_active_pane()
    
    def _select_item_by_path(self, file_list, item_path: Path) -> None:
        """Select an item in the file list by its path.
        
        Args:
            file_list: The FileListView instance.
            item_path: Path of the item to select.
        """
        target_path_str = str(item_path)
        
        # Find and select the item
        for i in range(file_list.topLevelItemCount()):
            item = file_list.topLevelItem(i)
            path_str = item.data(0, Qt.ItemDataRole.UserRole)
            if path_str == target_path_str:
                file_list.clearSelection()
                item.setSelected(True)
                file_list.setCurrentItem(item)
                file_list.scrollToItem(item)
                break