"""
Main application window.
"""

import ctypes
from pathlib import Path

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QMainWindow,
    QMenu,
    QPushButton,
    QSplitter,
    QStatusBar,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from src.config.settings import Settings
from src.config.themes import Themes
from src.core.launcher import FileLauncher
from src.ui.handlers.context_menu_handler import ContextMenuHandler
from src.ui.handlers.event_handler import EventHandler
from src.ui.handlers.navigation_handler import NavigationHandler
from src.ui.handlers.pane_manager import PaneManager
from src.ui.modules.file_list_view import FileListView
from src.ui.modules.menu_view import MenuView
from src.ui.modules.preview_widget import PreviewWidget
from src.ui.modules.sidebar_view import SidebarView
from src.ui.modules.toolbar_view import ToolbarView
from src.utils import get_asset_path
from src.winapi.shell_ops import ShellOperations


class MainWindow(QMainWindow):
    """
    Main application window for the dual-pane file explorer UI.

    Coordinates UI modules, navigation handlers, and system tray integration.

    Attributes:
        settings: Application settings manager
        themes: Theme manager for UI styling
        file_launcher: File launcher for open actions
        shell_ops: Windows shell operations wrapper
        initial_path: Optional initial path to open
        pane_manager: Pane state manager
        navigation_handler: Navigation handler for directory changes
        context_menu_handler: Context menu handler for file actions
        event_handler: Central event handler for signals
    """

    show_window_signal = pyqtSignal()

    def __init__(self, initial_path: Path | None = None, themes: Themes | None = None):
        """
        Initialize the main window and wire UI modules and handlers.

        Args:
            initial_path: Optional path to open on startup
            themes: Optional theme manager instance

        Returns:
            None
        """
        super().__init__()

        self.settings = Settings()
        self.themes = themes if themes else Themes()
        self.file_launcher = FileLauncher(self.settings)
        self.shell_ops = ShellOperations()

        self.initial_path = initial_path

        self.pane_manager = PaneManager(self)
        self.navigation_handler = NavigationHandler(self)
        self.context_menu_handler = ContextMenuHandler(self)
        self.event_handler = EventHandler(self)
        self._tray_notification_shown = False

        self._setup_ui()
        self._create_menu_bar()
        self._create_status_bar()
        self.event_handler.connect_signals()
        self._restore_window_state()

        self.navigation_handler.navigate_to(self.pane_manager.current_path_left, pane="left")
        self.navigation_handler.navigate_to(self.pane_manager.current_path_right, pane="right")

        self.sidebar.setFocus()
        self.pane_manager.update_pane_styles()

        self._setup_system_tray()

        self.show_window_signal.connect(self._bring_window_to_front)

    def _setup_ui(self) -> None:
        """
        Setup the user interface layout and widgets.

        Args:
            None

        Returns:
            None
        """
        self.setWindowTitle("Python Explorer")
        self.setMinimumSize(1024, 600)
        go_up_icon_path = get_asset_path("icon/level-up.png")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = SidebarView(self.settings)
        main_layout.addWidget(self.sidebar)

        right_side_layout = QVBoxLayout()
        right_side_layout.setContentsMargins(0, 0, 0, 0)
        right_side_layout.setSpacing(0)

        self.toolbar = ToolbarView(self)
        right_side_layout.addWidget(self.toolbar)

        panes_splitter = QSplitter(Qt.Orientation.Horizontal)
        panes_splitter.setContentsMargins(5, 5, 5, 5)
        panes_splitter.setHandleWidth(3)

        left_pane = QWidget()
        left_layout = QVBoxLayout(left_pane)
        left_layout.setContentsMargins(0, 0, 0, 0)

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
        self.address_bar_left.mousePressEvent = lambda e: (self.address_bar_left.selectAll())
        left_address_layout.addWidget(self.address_bar_left)

        self.btn_go_left = QPushButton("Go")
        self.btn_go_left.setMaximumWidth(50)
        left_address_layout.addWidget(self.btn_go_left)
        left_layout.addLayout(left_address_layout)

        self.file_list_left = FileListView()
        left_layout.addWidget(self.file_list_left)

        right_pane = QWidget()
        right_layout = QVBoxLayout(right_pane)
        right_layout.setContentsMargins(0, 0, 0, 0)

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
        self.address_bar_right.mousePressEvent = lambda e: (self.address_bar_right.selectAll())
        right_address_layout.addWidget(self.address_bar_right)

        self.btn_go_right = QPushButton("Go")
        self.btn_go_right.setMaximumWidth(50)
        right_address_layout.addWidget(self.btn_go_right)
        right_layout.addLayout(right_address_layout)

        self.file_list_right = FileListView()
        right_layout.addWidget(self.file_list_right)

        panes_splitter.addWidget(left_pane)
        panes_splitter.addWidget(right_pane)

        self.preview_widget = PreviewWidget(
            max_preview_size=self.settings.get_preview_max_size_bytes(),
            show_line_numbers=self.settings.get_preview_show_line_numbers(),
            themes=self.themes,
            enabled_types=self.settings.get_preview_enabled_types(),
            disabled_extensions=self.settings.get_preview_disabled_extensions(),
        )
        self.preview_widget.setVisible(self.settings.get_preview_pane_visible())
        panes_splitter.addWidget(self.preview_widget)

        panes_splitter.setStretchFactor(0, 4)
        panes_splitter.setStretchFactor(1, 4)
        panes_splitter.setStretchFactor(2, 2)

        right_side_layout.addWidget(panes_splitter)

        main_layout.addLayout(right_side_layout)

    def _create_menu_bar(self) -> None:
        """
        Create and attach the application menu bar.

        Args:
            None

        Returns:
            None
        """
        self.menu_bar = MenuView(self)
        self.setMenuBar(self.menu_bar)

    def _create_status_bar(self) -> None:
        """
        Create and attach the status bar.

        Args:
            None

        Returns:
            None
        """
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def _restore_window_state(self) -> None:
        """
        Restore window geometry from saved settings.

        Args:
            None

        Returns:
            None
        """
        geometry = self.settings.get_window_geometry()
        self.setGeometry(geometry["x"], geometry["y"], geometry["width"], geometry["height"])

    def keyPressEvent(self, event) -> None:
        """
        Handle key press events for pane switching.

        Args:
            event: Key event dispatched by Qt

        Returns:
            None
        """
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
        """
        Setup the system tray icon and context menu.

        Args:
            None

        Returns:
            None
        """
        self.tray_icon = QSystemTrayIcon(self)

        icon_path = get_asset_path("appicon.ico")
        if icon_path.exists():
            self.tray_icon.setIcon(QIcon(str(icon_path)))
        else:
            self.tray_icon.setIcon(self.windowIcon())

        tray_menu = QMenu()

        show_action = QAction("Show", self)
        show_action.triggered.connect(self._bring_window_to_front)
        tray_menu.addAction(show_action)
        tray_menu.addSeparator()

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self._exit_application)
        tray_menu.addAction(exit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.setToolTip("Python Explorer")

        self.tray_icon.activated.connect(self._on_tray_icon_activated)
        self.tray_icon.show()

    def _on_tray_icon_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """
        Handle tray icon activation events.

        Args:
            reason: Activation reason from the system tray icon

        Returns:
            None
        """
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._bring_window_to_front()

    def _bring_window_to_front(self) -> None:
        """
        Bring the window to the front and make it the active window.

        Args:
            None

        Returns:
            None
        """
        self.show()

        if self.isMinimized():
            self.showNormal()

        self.raise_()

        self.activateWindow()

        try:
            hwnd = int(self.winId())
            ctypes.windll.user32.SetForegroundWindow(hwnd)
        except Exception:
            pass

    def _exit_application(self) -> None:
        """
        Fully exit the application after saving state.

        Args:
            None

        Returns:
            None
        """
        geometry = self.geometry()
        self.settings.set_window_geometry(
            geometry.width(), geometry.height(), geometry.x(), geometry.y()
        )
        self.settings.save()

        self.tray_icon.hide()

        QApplication.quit()

    def closeEvent(self, event) -> None:
        """
        Handle window close event by hiding to the system tray.

        Args:
            event: Close event dispatched by Qt

        Returns:
            None
        """
        geometry = self.geometry()
        self.settings.set_window_geometry(
            geometry.width(), geometry.height(), geometry.x(), geometry.y()
        )

        self.settings.save()
        event.ignore()
        self.hide()

        if self.settings.get_show_tray_notification():
            if not hasattr(self, "_tray_notification_shown"):
                self._tray_notification_shown = True
                self.tray_icon.showMessage(
                    "Python Explorer",
                    "Application minimized to tray. Use Win+Y to restore or right-click tray icon.",
                    QSystemTrayIcon.MessageIcon.Information,
                    2000,
                )

    def toggle_preview_pane(self, visible: bool) -> None:
        """
        Toggle the preview pane visibility and persist the setting.

        Args:
            visible: Whether the preview pane should be visible

        Returns:
            None
        """
        self.preview_widget.setVisible(visible)
        self.settings.set_preview_pane_visible(visible)

        if not visible:
            self.preview_widget.clear_preview()

    def update_preview(self, path: Path) -> None:
        """
        Update the preview widget with the selected file.

        Args:
            path: Path to the file to preview

        Returns:
            None
        """
        if not self.settings.get_preview_pane_visible():
            return

        if path is None or not path.is_file():
            self.preview_widget.clear_preview()
            return

        try:
            file_size = path.stat().st_size
            max_size = self.settings.get_preview_max_size_bytes()

            if file_size > max_size:
                self.preview_widget.show_file_too_large(path, file_size)
                return
        except OSError:
            self.preview_widget.clear_preview()
            return

        if self.preview_widget.is_previewable(path):
            self.preview_widget.preview_file(path)
        else:
            self.preview_widget.show_not_previewable(path)

    def open_path_in_pane(self, path: Path, pane: str) -> None:
        """
        Open a path in the specified pane for IPC requests.

        Args:
            path: Path to open (directory)
            pane: Which pane to open in ('left' or 'right')

        Returns:
            None
        """
        if not path.exists():
            return
        if path.is_file():
            path = path.parent

        self.navigation_handler.navigate_to(path, pane=pane)
        self.pane_manager.active_pane = pane
        self.pane_manager.update_pane_styles()

        if pane == "left":
            self.file_list_left.setFocus()
        else:
            self.file_list_right.setFocus()
