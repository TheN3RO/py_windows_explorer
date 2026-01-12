"""
Main application window.
"""
from pathlib import Path
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QStatusBar
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon

from src.config.settings import Settings
from src.config.themes import Themes
from src.core.launcher import FileLauncher
from src.ui.modules.file_list_view import FileListView
from src.ui.modules.sidebar_view import SidebarView
from src.ui.modules.menu_view import MenuView
from src.ui.modules.toolbar_view import ToolbarView
from src.winapi.shell_ops import ShellOperations

# Import handlers
from src.ui.handlers.navigation_handler import NavigationHandler
from src.ui.handlers.event_handler import EventHandler
from src.ui.handlers.context_menu_handler import ContextMenuHandler
from src.ui.handlers.pane_manager import PaneManager


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self, initial_path: Optional[Path] = None, themes: Optional[Themes] = None):
        super().__init__()
        
        # Initialize components
        self.settings = Settings()
        self.themes = themes if themes else Themes()
        self.file_launcher = FileLauncher(self.settings)
        self.shell_ops = ShellOperations()
        
        # Store initial path for pane manager
        self.initial_path = initial_path
        
        # Initialize handlers
        self.pane_manager = PaneManager(self)
        self.navigation_handler = NavigationHandler(self)
        self.context_menu_handler = ContextMenuHandler(self)
        self.event_handler = EventHandler(self)
        
        # Setup UI and connections
        self._setup_ui()
        self._create_menu_bar()
        self._create_status_bar()
        self.event_handler.connect_signals()
        self._restore_window_state()
        
        # Load initial directories
        self.navigation_handler.navigate_to(self.pane_manager.current_path_left, pane='left')
        self.navigation_handler.navigate_to(self.pane_manager.current_path_right, pane='right')
        
        # Set initial focus to sidebar and update styles
        self.sidebar.setFocus()
        self.pane_manager.update_pane_styles()
    
    def _setup_ui(self) -> None:
        """Setup the user interface."""
        self.setWindowTitle("Python Windows Explorer - Dual Pane")
        self.setMinimumSize(1024, 600)
        go_up_icon_path = Path(__file__).parent.parent / "assets" / "icon" / "level-up.png"
        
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
        
        # Create and add navigation toolbar
        self.toolbar = ToolbarView(self)
        right_side_layout.addWidget(self.toolbar)
        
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
        
        self.btn_up_left = QPushButton()
        self.btn_up_left.setIcon(QIcon(str(go_up_icon_path)))
        self.btn_up_left.setIconSize(QSize(12, 12))
        self.btn_up_left.setMaximumWidth(30)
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
        
        self.btn_up_right = QPushButton()
        self.btn_up_right.setIcon(QIcon(str(go_up_icon_path)))
        self.btn_up_right.setIconSize(QSize(12, 12))
        self.btn_up_right.setMaximumWidth(30)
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
        self.menu_bar = MenuView(self)
        self.setMenuBar(self.menu_bar)
    
    def _create_status_bar(self) -> None:
        """Create the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def _restore_window_state(self) -> None:
        """Restore window geometry from settings."""
        geometry = self.settings.get_window_geometry()
        self.setGeometry(
            geometry['x'],
            geometry['y'],
            geometry['width'],
            geometry['height']
        )
    
    def keyPressEvent(self, event) -> None:
        """Handle key press events for pane switching."""
        # Use Ctrl+Right to switch to next pane, Ctrl+Left to switch to previous
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if event.key() == Qt.Key.Key_Right:
                self.pane_manager.switch_to_next_pane()
                event.accept()
            elif event.key() == Qt.Key.Key_Left:
                self.pane_manager.switch_to_previous_pane()
                event.accept()
            else:
                super().keyPressEvent(event)
        else:
            super().keyPressEvent(event)
    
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
