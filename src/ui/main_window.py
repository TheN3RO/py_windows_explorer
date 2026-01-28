"""
Main application window.
"""
from pathlib import Path
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QStatusBar, QSystemTrayIcon, QMenu, QSplitter
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QIcon, QAction
import ctypes

from src.config.settings import Settings
from src.config.themes import Themes
from src.core.launcher import FileLauncher
from src.ui.modules.file_list_view import FileListView
from src.ui.modules.sidebar_view import SidebarView
from src.ui.modules.menu_view import MenuView
from src.ui.modules.toolbar_view import ToolbarView
from src.ui.modules.preview_widget import PreviewWidget
from src.winapi.shell_ops import ShellOperations
from src.utils import get_asset_path

# Import handlers
from src.ui.handlers.navigation_handler import NavigationHandler
from src.ui.handlers.event_handler import EventHandler
from src.ui.handlers.context_menu_handler import ContextMenuHandler
from src.ui.handlers.pane_manager import PaneManager


class MainWindow(QMainWindow):
    """Main application window."""
    
    # Signal emitted when global hotkey is pressed (for thread-safe GUI updates)
    show_window_signal = pyqtSignal()
    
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
        
        # Setup system tray
        self._setup_system_tray()
        
        # Connect the show window signal (for global hotkey thread-safe communication)
        self.show_window_signal.connect(self._bring_window_to_front)
    
    def _setup_ui(self) -> None:
        """Setup the user interface."""
        self.setWindowTitle("Python Explorer")
        self.setMinimumSize(1024, 600)
        go_up_icon_path = get_asset_path("icon/level-up.png")
        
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
        
        # Create dual-pane layout with splitter for resizing
        panes_splitter = QSplitter(Qt.Orientation.Horizontal)
        panes_splitter.setContentsMargins(5, 5, 5, 5)
        panes_splitter.setHandleWidth(3)
        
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
        self.address_bar_left.mousePressEvent = lambda e: (
            self.address_bar_left.selectAll()
        )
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
        self.address_bar_right.mousePressEvent = lambda e: (
            self.address_bar_right.selectAll()
        )
        right_address_layout.addWidget(self.address_bar_right)
        
        self.btn_go_right = QPushButton("Go")
        self.btn_go_right.setMaximumWidth(50)
        right_address_layout.addWidget(self.btn_go_right)
        
        right_layout.addLayout(right_address_layout)
        
        # Right file list
        self.file_list_right = FileListView()
        right_layout.addWidget(self.file_list_right)
        
        # Add panes to splitter
        panes_splitter.addWidget(left_pane)
        panes_splitter.addWidget(right_pane)
        
        # Create preview widget (to the right of panes)
        self.preview_widget = PreviewWidget(
            max_preview_size=self.settings.get_preview_max_size_bytes(),
            show_line_numbers=self.settings.get_preview_show_line_numbers(),
            themes=self.themes,
            enabled_types=self.settings.get_preview_enabled_types(),
            disabled_extensions=self.settings.get_preview_disabled_extensions()
        )
        self.preview_widget.setVisible(self.settings.get_preview_pane_visible())
        panes_splitter.addWidget(self.preview_widget)
        
        # Set initial splitter sizes (equal panes, smaller preview)
        # Total width will be divided: 40% left, 40% right, 20% preview
        panes_splitter.setStretchFactor(0, 4)  # Left pane
        panes_splitter.setStretchFactor(1, 4)  # Right pane
        panes_splitter.setStretchFactor(2, 2)  # Preview pane
        
        # Add splitter to right side layout
        right_side_layout.addWidget(panes_splitter)
        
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
    
    def _setup_system_tray(self) -> None:
        """Setup the system tray icon and menu."""
        # Create system tray icon
        self.tray_icon = QSystemTrayIcon(self)
        
        # Set tray icon (use app icon)
        icon_path = get_asset_path("appicon.ico")
        if icon_path.exists():
            self.tray_icon.setIcon(QIcon(str(icon_path)))
        else:
            # Fallback to window icon
            self.tray_icon.setIcon(self.windowIcon())
        
        # Create tray menu
        tray_menu = QMenu()
        
        # Show action
        show_action = QAction("Show", self)
        show_action.triggered.connect(self._bring_window_to_front)
        tray_menu.addAction(show_action)
        
        tray_menu.addSeparator()
        
        # Exit action
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self._exit_application)
        tray_menu.addAction(exit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.setToolTip("Python Explorer")
        
        # Double-click to show window
        self.tray_icon.activated.connect(self._on_tray_icon_activated)
        
        # Show the tray icon
        self.tray_icon.show()
    
    def _on_tray_icon_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """Handle tray icon activation (double-click, etc.)."""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._bring_window_to_front()
    
    def _bring_window_to_front(self) -> None:
        """Bring the window to the front and make it the active window."""
        # Show the window if hidden
        self.show()
        
        # Restore from minimized state if needed
        if self.isMinimized():
            self.showNormal()
        
        # Raise the window to the top
        self.raise_()
        
        # Activate the window (set focus)
        self.activateWindow()
        
        # Use Windows API to force foreground (more reliable on Windows)
        try:
            hwnd = int(self.winId())
            # SetForegroundWindow
            ctypes.windll.user32.SetForegroundWindow(hwnd)
        except Exception:
            pass  # Fallback already done with activateWindow()
    
    def _exit_application(self) -> None:
        """Fully exit the application."""
        # Save window geometry before exit
        geometry = self.geometry()
        self.settings.set_window_geometry(
            geometry.width(),
            geometry.height(),
            geometry.x(),
            geometry.y()
        )
        self.settings.save()
        
        # Hide tray icon
        self.tray_icon.hide()
        
        # Quit the application
        from PyQt6.QtWidgets import QApplication
        QApplication.quit()
    
    def closeEvent(self, event) -> None:
        """Handle window close event - hide to tray instead of exiting."""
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
        
        # Hide to system tray instead of closing
        event.ignore()
        self.hide()
        
        # Show tray notification if enabled
        if self.settings.get_show_tray_notification():
            if not hasattr(self, '_tray_notification_shown'):
                self._tray_notification_shown = True
                self.tray_icon.showMessage(
                    "Python Explorer",
                    "Application minimized to tray. Use Win+Y to restore or right-click tray icon.",
                    QSystemTrayIcon.MessageIcon.Information,
                    2000
                )
    
    def toggle_preview_pane(self, visible: bool) -> None:
        """Toggle the preview pane visibility.
        
        Args:
            visible: Whether the preview pane should be visible
        """
        self.preview_widget.setVisible(visible)
        self.settings.set_preview_pane_visible(visible)
        
        # Clear preview if hiding
        if not visible:
            self.preview_widget.clear_preview()
    
    def update_preview(self, path: Path) -> None:
        """Update the preview widget with the selected file.
        
        Args:
            path: Path to the file to preview
        """
        if not self.settings.get_preview_pane_visible():
            return
        
        if path is None or not path.is_file():
            self.preview_widget.clear_preview()
            return
        
        # Check if file is too large
        try:
            file_size = path.stat().st_size
            max_size = self.settings.get_preview_max_size_bytes()
            
            if file_size > max_size:
                self.preview_widget.show_file_too_large(path, file_size)
                return
        except OSError:
            self.preview_widget.clear_preview()
            return
        
        # Try to preview the file
        if self.preview_widget.is_previewable(path):
            self.preview_widget.preview_file(path)
        else:
            self.preview_widget.show_not_previewable(path)
    
    def open_path_in_pane(self, path: Path, pane: str) -> None:
        """Open a path in the specified pane.
        
        This is called from IPC when another instance requests to open a path.
        
        Args:
            path: Path to open (directory)
            pane: Which pane to open in ('left' or 'right')
        """
        if not path.exists():
            return
        
        # If path is a file, use its parent directory
        if path.is_file():
            path = path.parent
        
        # Navigate to the path in the specified pane
        self.navigation_handler.navigate_to(path, pane=pane)
        
        # Update the active pane
        self.pane_manager.active_pane = pane
        self.pane_manager.update_pane_styles()
        
        # Set focus to the target pane
        if pane == 'left':
            self.file_list_left.setFocus()
        else:
            self.file_list_right.setFocus()
