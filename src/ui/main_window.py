"""
Main application window.
"""
from pathlib import Path
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QToolBar,
    QLineEdit, QPushButton, QLabel, QStatusBar, QMenu, QMessageBox,
    QFileDialog, QComboBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QIcon, QKeySequence

from src.config.settings import Settings
from src.core.file_manager import FileManager
from src.core.launcher import FileLauncher
from src.core.sorter import SortCriteria, SortOrder, GroupCriteria
from src.ui.file_list_view import FileListView
from src.ui.settings_dialog import SettingsDialog
from src.winapi.shell_ops import ShellOperations


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self, initial_path: Optional[Path] = None):
        super().__init__()
        
        # Initialize components
        self.settings = Settings()
        self.file_manager = FileManager()
        self.file_manager.show_hidden = self.settings.get_show_hidden_files()
        self.file_manager.show_system = self.settings.get_show_system_files()
        self.file_launcher = FileLauncher(self.settings)
        self.shell_ops = ShellOperations()
        
        # Set initial path
        if initial_path and initial_path.exists():
            self.current_path = initial_path
        elif self.settings.get_last_path():
            self.current_path = Path(self.settings.get_last_path())
        else:
            self.current_path = Path.home()
        
        self._setup_ui()
        self._create_menu_bar()
        self._create_toolbar()
        self._create_status_bar()
        self._connect_signals()
        self._restore_window_state()
        
        # Load initial directory
        self.navigate_to(self.current_path)
    
    def _setup_ui(self) -> None:
        """Setup the user interface."""
        self.setWindowTitle("Python Windows Explorer")
        self.setMinimumSize(800, 600)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Address bar
        address_layout = QHBoxLayout()
        address_layout.setContentsMargins(5, 5, 5, 5)
        
        self.btn_back = QPushButton("←")
        self.btn_back.setMaximumWidth(40)
        self.btn_back.setToolTip("Go back")
        address_layout.addWidget(self.btn_back)
        
        self.btn_up = QPushButton("↑")
        self.btn_up.setMaximumWidth(40)
        self.btn_up.setToolTip("Go to parent directory")
        address_layout.addWidget(self.btn_up)
        
        self.address_bar = QLineEdit()
        self.address_bar.setPlaceholderText("Enter path...")
        address_layout.addWidget(self.address_bar)
        
        self.btn_go = QPushButton("Go")
        self.btn_go.setMaximumWidth(50)
        address_layout.addWidget(self.btn_go)
        
        layout.addLayout(address_layout)
        
        # Search bar
        search_layout = QHBoxLayout()
        search_layout.setContentsMargins(5, 0, 5, 5)
        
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
        
        layout.addLayout(search_layout)
        
        # File list view
        self.file_list = FileListView()
        layout.addWidget(self.file_list)
    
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
    
    def _create_toolbar(self) -> None:
        """Create the toolbar."""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # Add toolbar actions here if needed
    
    def _create_status_bar(self) -> None:
        """Create the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def _connect_signals(self) -> None:
        """Connect signals and slots."""
        self.btn_back.clicked.connect(self._go_back)
        self.btn_up.clicked.connect(self._go_up)
        self.btn_go.clicked.connect(self._navigate_from_address_bar)
        self.address_bar.returnPressed.connect(self._navigate_from_address_bar)
        
        self.search_bar.textChanged.connect(self._on_search_changed)
        self.sort_combo.currentIndexChanged.connect(self._on_sort_changed)
        self.group_combo.currentIndexChanged.connect(self._on_group_changed)
        
        self.file_list.item_double_clicked.connect(self._on_item_double_clicked)
        self.file_list.item_selected.connect(self._on_item_selected)
        self.file_list.context_menu_requested.connect(self._show_file_context_menu)
    
    def navigate_to(self, path: Path) -> None:
        """Navigate to a specific directory."""
        if path.is_file():
            path = path.parent
        
        if self.file_manager.set_path(path):
            self.current_path = path
            self.address_bar.setText(str(path))
            self.file_list.set_path(path)
            self.settings.set_last_path(str(path))
            self.status_bar.showMessage(f"{len(self.file_list.current_items)} items")
    
    def _navigate_from_address_bar(self) -> None:
        """Navigate to path entered in address bar."""
        path_text = self.address_bar.text().strip()
        if path_text:
            path = Path(path_text)
            if path.exists():
                self.navigate_to(path)
            else:
                QMessageBox.warning(self, "Invalid Path", f"Path does not exist: {path_text}")
    
    def _go_back(self) -> None:
        """Go back to previous directory (not implemented yet)."""
        # TODO: Implement navigation history
        pass
    
    def _go_up(self) -> None:
        """Go to parent directory."""
        parent = self.file_manager.get_parent_directory()
        if parent:
            self.navigate_to(parent)
    
    def _on_item_double_clicked(self, path: Path) -> None:
        """Handle double-click on item."""
        if path.is_dir():
            self.navigate_to(path)
        elif path.is_file():
            self.file_launcher.open_file(path)
    
    def _on_item_selected(self, path: Path) -> None:
        """Handle item selection."""
        if path.is_file():
            size = path.stat().st_size
            self.status_bar.showMessage(f"{path.name} - {self._format_size(size)}")
        else:
            self.status_bar.showMessage(f"{path.name} - Folder")
    
    def _on_search_changed(self, text: str) -> None:
        """Handle search text change."""
        self.file_list.filter_by_name(text)
    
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
        self.file_list.sort_by_criteria(criteria, SortOrder.ASCENDING)
    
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
        self.file_list.group_by_criteria(criteria)
    
    def _show_file_context_menu(self, path: Path, position) -> None:
        """Show context menu for a file or directory."""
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
    
    def _format_size(self, size: int) -> str:
        """Format file size."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"
    
    def _refresh(self) -> None:
        """Refresh the current directory."""
        self.file_list.refresh()
        self.status_bar.showMessage(f"{len(self.file_list.current_items)} items - Refreshed")
    
    def _toggle_hidden_files(self, checked: bool) -> None:
        """Toggle hidden files visibility."""
        self.settings.set_show_hidden_files(checked)
        self.file_manager.show_hidden = checked
        self._refresh()
    
    def _toggle_system_files(self, checked: bool) -> None:
        """Toggle system files visibility."""
        self.settings.set_show_system_files(checked)
        self.file_manager.show_system = checked
        self._refresh()
    
    def _open_location(self) -> None:
        """Open a directory selection dialog."""
        path = QFileDialog.getExistingDirectory(self, "Select Directory", str(self.current_path))
        if path:
            self.navigate_to(Path(path))
    
    def _open_settings(self) -> None:
        """Open settings dialog."""
        dialog = SettingsDialog(self.settings, self)
        if dialog.exec():
            # Settings were saved, refresh if needed
            self.file_manager.show_hidden = self.settings.get_show_hidden_files()
            self.file_manager.show_system = self.settings.get_show_system_files()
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
