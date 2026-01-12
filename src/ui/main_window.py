"""
Main application window.
"""
from pathlib import Path
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QToolBar,
    QLineEdit, QPushButton, QLabel, QStatusBar, QMenu, QMessageBox,
    QFileDialog, QComboBox, QTreeWidget
)
from PyQt6.QtGui import QAction, QKeySequence, QIcon
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve

from src.config.settings import Settings
from src.config.themes import Themes
from src.core.launcher import FileLauncher
from src.core.sorter import SortCriteria, SortOrder, GroupCriteria
from src.ui.modules.file_list_view import FileListView
from src.ui.modules.settings_dialog import SettingsDialog
from src.ui.modules.sidebar_view import SidebarView
from src.winapi.shell_ops import ShellOperations


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self, initial_path: Optional[Path] = None, themes: Optional[Themes] = None):
        super().__init__()
        
        # Initialize components
        self.settings = Settings()
        self.themes = themes if themes else Themes()
        self.file_launcher = FileLauncher(self.settings)
        self.shell_ops = ShellOperations()
        
        # Set initial paths for both panes
        if initial_path and initial_path.exists():
            self.current_path_left = initial_path
            self.current_path_right = initial_path
        elif self.settings.get_last_path():
            self.current_path_left = Path(self.settings.get_last_path())
            self.current_path_right = Path.home()
        else:
            self.current_path_left = Path.home()
            self.current_path_right = Path.home()
        
        # Track active pane (can be 'sidebar', 'left', or 'right')
        self.active_pane = 'sidebar'
        
        # Navigation history 
        self.navigation_history = []
        self.history_index = -1 
        
        self._setup_ui()
        self._create_menu_bar()
        self._create_status_bar()
        self._connect_signals()
        self._restore_window_state()
        
        # Load initial directories
        self.navigate_to(self.current_path_left, pane='left')
        self.navigate_to(self.current_path_right, pane='right')
        
        # Set initial focus to sidebar and update styles
        self.sidebar.setFocus()
        self._update_pane_styles()
        
        # Set initial focus to sidebar and update styles
        self.sidebar.setFocus()
        self._update_pane_styles()
    
    def _setup_ui(self) -> None:
        """Setup the user interface."""
        self.setWindowTitle("Python Windows Explorer - Dual Pane")
        self.setMinimumSize(1200, 600)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        self.sidebar = SidebarView(self.settings)
        main_layout.addWidget(self.sidebar)
        
        # Right side vertical layout
        right_side_layout = QVBoxLayout()
        right_side_layout.setContentsMargins(0, 0, 0, 0)
        right_side_layout.setSpacing(0)
        
        # Create and add navigation toolbar with search panel
        nav_toolbar_container = self._create_navigation_toolbar()
        right_side_layout.addWidget(nav_toolbar_container)
        
        # Create dual-pane layout
        panes_layout = QHBoxLayout()
        panes_layout.setSpacing(5)
        panes_layout.setContentsMargins(5, 5, 5, 5)
        
        # Left pane
        left_pane = QWidget()
        left_layout = QVBoxLayout(left_pane)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # Left address bar
        left_address_layout = QHBoxLayout()
        left_address_layout.setContentsMargins(0, 0, 0, 5)
        
        self.btn_up_left = QPushButton("↑")
        self.btn_up_left.setMaximumWidth(40)
        self.btn_up_left.setToolTip("Go to parent directory (Left)")
        left_address_layout.addWidget(self.btn_up_left)
        
        self.address_bar_left = QLineEdit()
        self.address_bar_left.setPlaceholderText("Enter path (Left)...")
        left_address_layout.addWidget(self.address_bar_left)
        
        self.btn_go_left = QPushButton("Go")
        self.btn_go_left.setMaximumWidth(50)
        left_address_layout.addWidget(self.btn_go_left)
        
        left_layout.addLayout(left_address_layout)
        
        # Left file list
        self.file_list_left = FileListView()
        left_layout.addWidget(self.file_list_left)
        
        # Right pane
        right_pane = QWidget()
        right_layout = QVBoxLayout(right_pane)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        # Right address bar
        right_address_layout = QHBoxLayout()
        right_address_layout.setContentsMargins(0, 0, 0, 5)
        
        self.btn_up_right = QPushButton("↑")
        self.btn_up_right.setMaximumWidth(40)
        self.btn_up_right.setToolTip("Go to parent directory (Right)")
        right_address_layout.addWidget(self.btn_up_right)
        
        self.address_bar_right = QLineEdit()
        self.address_bar_right.setPlaceholderText("Enter path (Right)...")
        right_address_layout.addWidget(self.address_bar_right)
        
        self.btn_go_right = QPushButton("Go")
        self.btn_go_right.setMaximumWidth(50)
        right_address_layout.addWidget(self.btn_go_right)
        
        right_layout.addLayout(right_address_layout)
        
        # Right file list
        self.file_list_right = FileListView()
        right_layout.addWidget(self.file_list_right)
        
        # Add panes to panes layout
        panes_layout.addWidget(left_pane)
        panes_layout.addWidget(right_pane)
        
        # Add panes layout to right side
        right_side_layout.addLayout(panes_layout)
        
        # Add right side to main layout
        main_layout.addLayout(right_side_layout)
    
    def _create_menu_bar(self) -> None:
        """Create the menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        open_action = QAction("&Open Location...", self)
        open_action.setShortcut(QKeySequence("Ctrl+O"))
        open_action.triggered.connect(self._open_location)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Navigate menu
        navigate_menu = menubar.addMenu("&Navigate")
        
        back_action = QAction("&Back", self)
        back_action.setShortcut(QKeySequence("Alt+Left"))
        back_action.triggered.connect(self._go_back)
        navigate_menu.addAction(back_action)
        
        forward_action = QAction("&Forward", self)
        forward_action.setShortcut(QKeySequence("Alt+Right"))
        forward_action.triggered.connect(self._go_forward)
        navigate_menu.addAction(forward_action)
        
        # View menu
        view_menu = menubar.addMenu("&View")
        
        self.show_hidden_action = QAction("Show &Hidden Files", self)
        self.show_hidden_action.setCheckable(True)
        self.show_hidden_action.setChecked(self.settings.get_show_hidden_files())
        self.show_hidden_action.triggered.connect(self._toggle_hidden_files)
        view_menu.addAction(self.show_hidden_action)
        
        self.show_system_action = QAction("Show &System Files", self)
        self.show_system_action.setCheckable(True)
        self.show_system_action.setChecked(self.settings.get_show_system_files())
        self.show_system_action.triggered.connect(self._toggle_system_files)
        view_menu.addAction(self.show_system_action)
        
        view_menu.addSeparator()
        
        refresh_action = QAction("&Refresh", self)
        refresh_action.setShortcut(QKeySequence("F5"))
        refresh_action.triggered.connect(self._refresh)
        view_menu.addAction(refresh_action)
        
        # Tools menu
        tools_menu = menubar.addMenu("&Tools")
        
        settings_action = QAction("&Settings...", self)
        settings_action.setShortcut(QKeySequence("Ctrl+,"))
        settings_action.triggered.connect(self._open_settings)
        tools_menu.addAction(settings_action)
        
        tools_menu.addSeparator()
        
        context_menu_action = QAction("Install Context Menu", self)
        context_menu_action.triggered.connect(self._install_context_menu)
        tools_menu.addAction(context_menu_action)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("&About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _create_navigation_toolbar(self) -> QWidget:
        """Create the navigation toolbar with search panel."""
        # Create toolbar
        toolbar = QToolBar("Navigation Toolbar")
        toolbar.setMovable(False)
        
        # Back button with icon
        self.btn_back = QPushButton()
        back_icon_path = Path(__file__).parent.parent / "assets" / "icon" / "angle-square-left.png"
        self.btn_back.setIcon(QIcon(str(back_icon_path)))
        self.btn_back.setToolTip("Go back (Alt+Left)")
        self.btn_back.setEnabled(False)
        self.btn_back.setFlat(True)
        self.btn_back.setStyleSheet("QPushButton { border: none; }")
        toolbar.addWidget(self.btn_back)
        
        # Forward button with icon
        self.btn_forward = QPushButton()
        forward_icon_path = Path(__file__).parent.parent / "assets" / "icon" / "angle-square-right.png"
        self.btn_forward.setIcon(QIcon(str(forward_icon_path)))
        self.btn_forward.setToolTip("Go forward (Alt+Right)")
        self.btn_forward.setEnabled(False)
        self.btn_forward.setFlat(True)
        self.btn_forward.setStyleSheet("QPushButton { border: none; }")
        toolbar.addWidget(self.btn_forward)
        
        # Add spacer
        # toolbar.addSeparator()
        
        # Collapsible search/filter toggle button
        self.search_toggle_btn = QPushButton()
        filter_icon_path = Path(__file__).parent.parent / "assets" / "icon" / "filter.png"
        self.search_toggle_btn.setIcon(QIcon(str(filter_icon_path)))
        self.search_toggle_btn.setToolTip("Show Search/Filter Options")
        self.search_toggle_btn.setCheckable(True)
        self.search_toggle_btn.setMaximumHeight(30)
        toolbar.addWidget(self.search_toggle_btn)
        
        # Create search panel next to filter button
        self._create_search_panel()
        toolbar.addWidget(self.search_panel)
        
        return toolbar
    
    def _create_search_panel(self) -> None:
        """Create the search/filter panel."""
        # Search panel widget
        self.search_panel = QWidget()
        self.search_panel.setMaximumWidth(0)  # Start collapsed
        search_layout = QHBoxLayout(self.search_panel)
        search_layout.setContentsMargins(5, 5, 5, 5)
        
        # Search controls in one horizontal line
        search_layout.addWidget(QLabel("Search:"))
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Filter by name...")
        search_layout.addWidget(self.search_bar)
        
        search_layout.addWidget(QLabel("Sort:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Name", "Size", "Modified Date", "Created Date", "Extension", "Type"
        ])
        search_layout.addWidget(self.sort_combo)
        
        search_layout.addWidget(QLabel("Group:"))
        self.group_combo = QComboBox()
        self.group_combo.addItems([
            "None", "Type", "Extension", "Modified Date", "Size"
        ])
        search_layout.addWidget(self.group_combo)
        
        # Create animation for showing/hiding
        self.search_panel_animation = QPropertyAnimation(self.search_panel, b"maximumWidth")
        self.search_panel_animation.setDuration(200)  # 200ms animation
        self.search_panel_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
    
    def _create_status_bar(self) -> None:
        """Create the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def _connect_signals(self) -> None:
        """Connect signals and slots."""
        # Search toggle
        self.search_toggle_btn.toggled.connect(self._toggle_search_panel)
        
        # Shared navigation buttons
        self.btn_back.clicked.connect(self._go_back)
        self.btn_forward.clicked.connect(self._go_forward)
        
        # Sidebar signals
        self.sidebar.folder_selected.connect(self._on_sidebar_folder_selected)
        
        # Connect focus events to update active pane
        self.sidebar.focusInEvent = lambda e: self._on_pane_focused('sidebar', e)
        self.file_list_left.focusInEvent = lambda e: self._on_pane_focused('left', e)
        self.file_list_right.focusInEvent = lambda e: self._on_pane_focused('right', e)
        
        # Left pane signals
        self.btn_up_left.clicked.connect(lambda: self._go_up('left'))
        self.btn_go_left.clicked.connect(lambda: self._navigate_from_address_bar('left'))
        self.address_bar_left.returnPressed.connect(lambda: self._navigate_from_address_bar('left'))
        self.file_list_left.item_double_clicked.connect(lambda path: self._on_item_double_clicked(path, 'left'))
        self.file_list_left.item_selected.connect(lambda path: self._on_item_selected(path, 'left'))
        self.file_list_left.context_menu_requested.connect(lambda path, pos: self._show_file_context_menu(path, pos, 'left'))
        self.file_list_left.go_up_requested.connect(lambda: self._go_up('left'))
        
        # Right pane signals
        self.btn_up_right.clicked.connect(lambda: self._go_up('right'))
        self.btn_go_right.clicked.connect(lambda: self._navigate_from_address_bar('right'))
        self.address_bar_right.returnPressed.connect(lambda: self._navigate_from_address_bar('right'))
        self.file_list_right.item_double_clicked.connect(lambda path: self._on_item_double_clicked(path, 'right'))
        self.file_list_right.item_selected.connect(lambda path: self._on_item_selected(path, 'right'))
        self.file_list_right.context_menu_requested.connect(lambda path, pos: self._show_file_context_menu(path, pos, 'right'))
        self.file_list_right.go_up_requested.connect(lambda: self._go_up('right'))
        
        # Search and filter signals
        self.search_bar.textChanged.connect(self._on_search_changed)
        self.sort_combo.currentIndexChanged.connect(self._on_sort_changed)
        self.group_combo.currentIndexChanged.connect(self._on_group_changed)
    
    def _toggle_search_panel(self, checked: bool) -> None:
        """Toggle the visibility of the search panel with animation."""
        if checked:
            self.search_panel_animation.setStartValue(0)
            self.search_panel_animation.setEndValue(600)
            self.search_panel_animation.start()
        else:
            self.search_panel_animation.setStartValue(600)
            self.search_panel_animation.setEndValue(0)
            self.search_panel_animation.start()
    
    def _get_active_file_list(self) -> FileListView:
        """Get the currently active file list view."""
        if self.active_pane == 'left':
            return self.file_list_left
        elif self.active_pane == 'right':
            return self.file_list_right
        else:  
            return self.file_list_left
    
    def _get_file_list(self, pane: str) -> FileListView:
        """Get the file list view for the specified pane."""
        return self.file_list_left if pane == 'left' else self.file_list_right
    
    def _get_address_bar(self, pane: str) -> QLineEdit:
        """Get the address bar for the specified pane."""
        return self.address_bar_left if pane == 'left' else self.address_bar_right
    
    def _get_current_path(self, pane: str) -> Path:
        """Get the current path for the specified pane."""
        return self.current_path_left if pane == 'left' else self.current_path_right
    
    def _set_current_path(self, pane: str, path: Path) -> None:
        """Set the current path for the specified pane."""
        if pane == 'left':
            self.current_path_left = path
        else:
            self.current_path_right = path
    
    def navigate_to(self, path: Path, pane: str = 'left', add_to_history: bool = True) -> None:
        """Navigate to a specific directory in the specified pane."""
        if path.is_file():
            path = path.parent
        
        file_list = self._get_file_list(pane)
        address_bar = self._get_address_bar(pane)
        
        file_list.set_path(path)
        self._set_current_path(pane, path)
        address_bar.setText(str(path))
        
        if pane == 'left':
            self.settings.set_last_path(str(path))
        
        self.settings.add_recent_folder(str(path))
        self.settings.save()
        self.sidebar.refresh()
        
        if add_to_history:
            self._add_to_history(pane, path)
        
        self._update_status_bar(pane)
    
    def _on_sidebar_folder_selected(self, path: Path, pane: str) -> None:
        """Handle folder selection from sidebar."""
        self.active_pane = pane
        self.navigate_to(path, pane)
    
    def _navigate_from_address_bar(self, pane: str) -> None:
        """Navigate to path entered in address bar."""
        address_bar = self._get_address_bar(pane)
        path_text = address_bar.text().strip()
        if path_text:
            path = Path(path_text)
            if path.exists():
                self.navigate_to(path, pane)
            else:
                QMessageBox.warning(self, "Invalid Path", f"Path does not exist: {path_text}")
    
    def _add_to_history(self, pane: str, path: Path) -> None:
        """Add a navigation entry to history."""
        if self.history_index < len(self.navigation_history) - 1:
            self.navigation_history = self.navigation_history[:self.history_index + 1]
        
        self.navigation_history.append((pane, path))
        self.history_index = len(self.navigation_history) - 1
        
        self._update_navigation_buttons()
    
    def _update_navigation_buttons(self) -> None:
        """Update the enabled state of navigation buttons."""
        self.btn_back.setEnabled(self.history_index > 0)
        self.btn_forward.setEnabled(self.history_index < len(self.navigation_history) - 1)
    
    def _go_back(self) -> None:
        """Go back in navigation history."""
        if self.history_index > 0:
            self.history_index -= 1
            pane, path = self.navigation_history[self.history_index]
            self.active_pane = pane
            self.navigate_to(path, pane, add_to_history=False)
            self._update_navigation_buttons()
    
    def _go_forward(self) -> None:
        """Go forward in navigation history."""
        if self.history_index < len(self.navigation_history) - 1:
            self.history_index += 1
            pane, path = self.navigation_history[self.history_index]
            self.active_pane = pane
            self.navigate_to(path, pane, add_to_history=False)
            self._update_navigation_buttons()
    
    def _go_up(self, pane: str) -> None:
        """Go to parent directory."""
        current_path = self._get_current_path(pane)
        parent = current_path.parent
        if parent and parent != current_path:
            self.navigate_to(parent, pane)
    
    def _on_item_double_clicked(self, path: Path, pane: str) -> None:
        """Handle double-click on item."""
        self.active_pane = pane
        if path.is_dir():
            self.navigate_to(path, pane)
        elif path.is_file():
            self.file_launcher.open_file(path)
    
    def _on_item_selected(self, path: Path, pane: str) -> None:
        """Handle item selection."""
        self.active_pane = pane
        if path.is_file():
            size = path.stat().st_size
            self.status_bar.showMessage(f"[{pane.upper()}] {path.name} - {self._format_size(size)}")
        else:
            self.status_bar.showMessage(f"[{pane.upper()}] {path.name} - Folder")
    
    def _update_status_bar(self, pane: str) -> None:
        """Update status bar with item count."""
        file_list = self._get_file_list(pane)
        pane_names = {
            'sidebar': 'Sidebar',
            'left': 'Left Pane',
            'right': 'Right Pane'
        }
        self.status_bar.showMessage(f"Active: {pane_names[self.active_pane]} | [{pane.upper()}] {len(file_list.current_items)} items | Use Ctrl+Left/Right to switch panes")
    
    def _on_search_changed(self, text: str) -> None:
        """Handle search text change."""
        file_list = self._get_active_file_list()
        file_list.filter_by_name(text)
    
    def _on_sort_changed(self, index: int) -> None:
        """Handle sort criteria change."""
        criteria_map = {
            0: SortCriteria.NAME,
            1: SortCriteria.SIZE,
            2: SortCriteria.MODIFIED_DATE,
            3: SortCriteria.CREATED_DATE,
            4: SortCriteria.EXTENSION,
            5: SortCriteria.TYPE,
        }
        criteria = criteria_map.get(index, SortCriteria.NAME)
        file_list = self._get_active_file_list()
        file_list.sort_by_criteria(criteria, SortOrder.ASCENDING)
    
    def _on_group_changed(self, index: int) -> None:
        """Handle group criteria change."""
        criteria_map = {
            0: GroupCriteria.NONE,
            1: GroupCriteria.TYPE,
            2: GroupCriteria.EXTENSION,
            3: GroupCriteria.MODIFIED_DATE,
            4: GroupCriteria.SIZE,
        }
        criteria = criteria_map.get(index, GroupCriteria.NONE)
        file_list = self._get_active_file_list()
        file_list.group_by_criteria(criteria)
    
    def _show_file_context_menu(self, path: Path, position, pane: str) -> None:
        """Show context menu for a file or directory."""
        self.active_pane = pane
        menu = QMenu(self)
        
        if path.is_file():
            open_action = QAction("Open", self)
            open_action.triggered.connect(lambda: self.file_launcher.open_file(path))
            menu.addAction(open_action)
            
            # Add custom editors
            editors = self.file_launcher.get_available_editors_for_file(path)
            if editors:
                open_with_menu = menu.addMenu("Open With")
                for editor in editors:
                    action = QAction(editor, self)
                    action.triggered.connect(
                        lambda checked, e=editor: self.file_launcher.open_file(path, e)
                    )
                    open_with_menu.addAction(action)
            
            menu.addSeparator()
        
        if path.is_dir():
            open_in_explorer = QAction("Open in Explorer", self)
            open_in_explorer.triggered.connect(lambda: self.file_launcher.open_directory(path))
            menu.addAction(open_in_explorer)
            
            open_in_terminal = QAction("Open in Terminal", self)
            open_in_terminal.triggered.connect(lambda: self.file_launcher.open_in_terminal(path))
            menu.addAction(open_in_terminal)
            
            menu.addSeparator()
            
            # Add to favorites
            if self.settings.is_favorite(str(path)):
                remove_fav = QAction("Remove from Favorites", self)
                remove_fav.triggered.connect(lambda: self._remove_from_favorites(path))
                menu.addAction(remove_fav)
            else:
                add_fav = QAction("Add to Favorites", self)
                add_fav.triggered.connect(lambda: self._add_to_favorites(path))
                menu.addAction(add_fav)
            
            menu.addSeparator()
        
        properties_action = QAction("Properties", self)
        properties_action.triggered.connect(lambda: self.shell_ops.open_properties_dialog(path))
        menu.addAction(properties_action)
        
        menu.addSeparator()
        
        delete_action = QAction("Delete (to Recycle Bin)", self)
        delete_action.triggered.connect(lambda: self._delete_item(path))
        menu.addAction(delete_action)
        
        menu.exec(position)
    
    def _delete_item(self, path: Path) -> None:
        """Delete item to recycle bin."""
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Move '{path.name}' to Recycle Bin?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.shell_ops.send_to_recycle_bin(path):
                self._refresh()
                self.status_bar.showMessage(f"Moved '{path.name}' to Recycle Bin")
            else:
                QMessageBox.warning(self, "Error", "Failed to delete item")
    
    def _add_to_favorites(self, path: Path) -> None:
        """Add folder to favorites."""
        if self.settings.add_favorite_folder(str(path)):
            self.settings.save()
            self.sidebar.refresh()
            QMessageBox.information(self, "Added to Favorites", 
                                   f"{path.name} has been added to your favorites.")
        else:
            QMessageBox.information(self, "Already in Favorites", 
                                   f"{path.name} is already in your favorites.")
    
    def _remove_from_favorites(self, path: Path) -> None:
        """Remove folder from favorites."""
        if self.settings.remove_favorite_folder(str(path)):
            self.settings.save()
            self.sidebar.refresh()
            QMessageBox.information(self, "Removed from Favorites", 
                                   f"{path.name} has been removed from your favorites.")
    
    def _format_size(self, size: int) -> str:
        """Format file size."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"
    
    def _refresh(self) -> None:
        """Refresh the current directory."""
        # Refresh both panes
        self.file_list_left.refresh()
        self.file_list_right.refresh()
        self._update_status_bar('left')
        self._update_status_bar('right')
    
    def _toggle_hidden_files(self, checked: bool) -> None:
        """Toggle hidden files visibility."""
        self.settings.set_show_hidden_files(checked)
        self.file_list_left.file_manager.show_hidden = checked
        self.file_list_right.file_manager.show_hidden = checked
        self._refresh()
    
    def _toggle_system_files(self, checked: bool) -> None:
        """Toggle system files visibility."""
        self.settings.set_show_system_files(checked)
        self.file_list_left.file_manager.show_system = checked
        self.file_list_right.file_manager.show_system = checked
        self._refresh()
    
    def _open_location(self) -> None:
        """Open a directory selection dialog."""
        path = QFileDialog.getExistingDirectory(self, "Select Directory", str(self.current_path_left))
        if path:
            self.navigate_to(Path(path), self.active_pane)
    
    def _open_settings(self) -> None:
        """Open settings dialog."""
        dialog = SettingsDialog(self.settings, self)
        if dialog.exec():
            self.file_list_left.file_manager.show_hidden = self.settings.get_show_hidden_files()
            self.file_list_left.file_manager.show_system = self.settings.get_show_system_files()
            self.file_list_right.file_manager.show_hidden = self.settings.get_show_hidden_files()
            self.file_list_right.file_manager.show_system = self.settings.get_show_system_files()
            self._refresh()
    
    def _install_context_menu(self) -> None:
        """Install Windows context menu integration."""
        from src.winapi.context_menu import ContextMenuIntegration
        
        reply = QMessageBox.question(
            self,
            "Install Context Menu",
            "Install context menu for directories?\n\n"
            "This will add 'Open with Python Explorer' to the right-click menu.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if ContextMenuIntegration.register_directory_context_menu(admin=False):
                QMessageBox.information(
                    self,
                    "Success",
                    "Context menu installed successfully!"
                )
            else:
                QMessageBox.warning(
                    self,
                    "Error",
                    "Failed to install context menu. Try running as administrator."
                )
    
    def _show_about(self) -> None:
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About Python Windows Explorer",
            "Python Windows Explorer v0.1.0\n\n"
            "A fast file browser for Windows built with Python and PyQt6.\n\n"
            "© 2025 TheN3RO"
        )
    
    def _restore_window_state(self) -> None:
        """Restore window geometry from settings."""
        geometry = self.settings.get_window_geometry()
        self.setGeometry(
            geometry['x'],
            geometry['y'],
            geometry['width'],
            geometry['height']
        )
    
    def _on_pane_focused(self, pane: str, event) -> None:
        """Handle pane focus event."""
        self.active_pane = pane
        self._update_pane_styles()
        # Call the original focusInEvent
        if pane == 'sidebar':
            QTreeWidget.focusInEvent(self.sidebar, event)
        else:
            QTreeWidget.focusInEvent(self.file_list_left if pane == 'left' else self.file_list_right, event)
    
    def keyPressEvent(self, event) -> None:
        """Handle key press events for pane switching."""
        from PyQt6.QtCore import Qt
        
        # Use Ctrl+Right to switch to next pane, Ctrl+Left to switch to previous
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if event.key() == Qt.Key.Key_Right:
                self._switch_to_next_pane()
                event.accept()
            elif event.key() == Qt.Key.Key_Left:
                self._switch_to_previous_pane()
                event.accept()
            else:
                super().keyPressEvent(event)
        else:
            super().keyPressEvent(event)
    
    def _switch_to_next_pane(self) -> None:
        """Switch to the next pane (sidebar -> left -> right -> sidebar)."""
        if self.active_pane == 'sidebar':
            self.active_pane = 'left'
            self.file_list_left.setFocus()
            self._update_pane_styles()
        elif self.active_pane == 'left':
            self.active_pane = 'right'
            self.file_list_right.setFocus()
            self._update_pane_styles()
        elif self.active_pane == 'right':
            self.active_pane = 'sidebar'
            self.sidebar.setFocus()
            self._update_pane_styles()
    
    def _switch_to_previous_pane(self) -> None:
        """Switch to the previous pane (sidebar <- left <- right <- sidebar)."""
        if self.active_pane == 'sidebar':
            self.active_pane = 'right'
            self.file_list_right.setFocus()
            self._update_pane_styles()
        elif self.active_pane == 'right':
            self.active_pane = 'left'
            self.file_list_left.setFocus()
            self._update_pane_styles()
        elif self.active_pane == 'left':
            self.active_pane = 'sidebar'
            self.sidebar.setFocus()
            self._update_pane_styles()
    
    def _update_pane_styles(self) -> None:
        """Update visual styles to highlight the active pane."""
        # Reset all pane styles
        self.sidebar.setStyleSheet("")
        self.file_list_left.setStyleSheet("")
        self.file_list_right.setStyleSheet("")
        
        # Highlight active pane with a border using theme color
        active_style = self.themes.generate_active_pane_style()
        
        pane_names = {
            'sidebar': 'Sidebar',
            'left': 'Left Pane',
            'right': 'Right Pane'
        }
        
        if self.active_pane == 'sidebar':
            self.sidebar.setStyleSheet(active_style)
        elif self.active_pane == 'left':
            self.file_list_left.setStyleSheet(active_style)
        elif self.active_pane == 'right':
            self.file_list_right.setStyleSheet(active_style)
        
        # Update status bar with focused pane info
        self.status_bar.showMessage(f"Active: {pane_names[self.active_pane]} | Use Ctrl+Left/Right to switch panes")
    
    def closeEvent(self, event) -> None:
        """Handle window close event."""
        # Save window geometry
        geometry = self.geometry()
        self.settings.set_window_geometry(
            geometry.width(),
            geometry.height(),
            geometry.x(),
            geometry.y()
        )
        
        # Save settings
        self.settings.save()
        
        event.accept()
