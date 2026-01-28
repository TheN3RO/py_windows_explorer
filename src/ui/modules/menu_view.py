"""Menu bar view for the application."""
from pathlib import Path
from PyQt6.QtWidgets import QMenuBar, QMessageBox, QFileDialog
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtCore import pyqtSignal


class MenuView(QMenuBar):
    """Custom menu bar with integrated menu actions."""
    
    # Signals
    refresh_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.show_hidden_action = None
        self.show_system_action = None
        self.show_preview_action = None
        self._create_menus()
    
    def _create_menus(self) -> None:
        """Create all menu items."""
        if not self.parent_window:
            return
        
        # File menu
        file_menu = self.addMenu("&File")
        
        open_action = QAction("&Open Location...", self)
        open_action.setShortcut(QKeySequence("Ctrl+O"))
        open_action.triggered.connect(self.open_location)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.parent_window.close)
        file_menu.addAction(exit_action)
        
        # Navigate menu
        navigate_menu = self.addMenu("&Navigate")
        
        back_action = QAction("&Back", self)
        back_action.setShortcut(QKeySequence("Alt+Left"))
        back_action.triggered.connect(self._go_back)
        navigate_menu.addAction(back_action)
        
        forward_action = QAction("&Forward", self)
        forward_action.setShortcut(QKeySequence("Alt+Right"))
        forward_action.triggered.connect(self._go_forward)
        navigate_menu.addAction(forward_action)
        
        # View menu
        view_menu = self.addMenu("&View")
        
        self.show_hidden_action = QAction("Show &Hidden Files", self)
        self.show_hidden_action.setCheckable(True)
        self.show_hidden_action.setChecked(
            self.parent_window.settings.get_show_hidden_files()
        )
        self.show_hidden_action.triggered.connect(self.toggle_hidden_files)
        view_menu.addAction(self.show_hidden_action)
        
        self.show_system_action = QAction("Show &System Files", self)
        self.show_system_action.setCheckable(True)
        self.show_system_action.setChecked(
            self.parent_window.settings.get_show_system_files()
        )
        self.show_system_action.triggered.connect(self.toggle_system_files)
        view_menu.addAction(self.show_system_action)
        
        view_menu.addSeparator()
        
        self.show_preview_action = QAction("Show &Preview Pane", self)
        self.show_preview_action.setCheckable(True)
        self.show_preview_action.setChecked(
            self.parent_window.settings.get_preview_pane_visible()
        )
        self.show_preview_action.setShortcut(QKeySequence("Ctrl+P"))
        self.show_preview_action.triggered.connect(self.toggle_preview_pane)
        view_menu.addAction(self.show_preview_action)
        
        view_menu.addSeparator()
        
        refresh_action = QAction("&Refresh", self)
        refresh_action.setShortcut(QKeySequence("F5"))
        refresh_action.triggered.connect(self.refresh)
        view_menu.addAction(refresh_action)
        
        # Tools menu
        tools_menu = self.addMenu("&Tools")
        
        settings_action = QAction("&Settings...", self)
        settings_action.setShortcut(QKeySequence("Ctrl+,"))
        settings_action.triggered.connect(self.open_settings)
        tools_menu.addAction(settings_action)
        
        tools_menu.addSeparator()
        
        context_menu_action = QAction("Install Context Menu", self)
        context_menu_action.triggered.connect(self.install_context_menu)
        tools_menu.addAction(context_menu_action)
        
        # Help menu
        help_menu = self.addMenu("&Help")
        
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def _go_back(self) -> None:
        """Go back in navigation history."""
        if self.parent_window and hasattr(self.parent_window, 'navigation_handler'):
            self.parent_window.navigation_handler.go_back()
    
    def _go_forward(self) -> None:
        """Go forward in navigation history."""
        if self.parent_window and hasattr(self.parent_window, 'navigation_handler'):
            self.parent_window.navigation_handler.go_forward()
    
    def open_location(self) -> None:
        """Open a directory selection dialog."""
        if not self.parent_window:
            return
        
        path = QFileDialog.getExistingDirectory(
            self.parent_window,
            "Select Directory",
            str(self.parent_window.pane_manager.get_current_path('left'))
        )
        if path:
            self.parent_window.navigation_handler.navigate_to(
                Path(path),
                self.parent_window.pane_manager.active_pane
            )
    
    def open_settings(self) -> None:
        """Open settings dialog."""
        if not self.parent_window:
            return
        
        from src.ui.dialogs.settings_dialog import SettingsDialog
        
        dialog = SettingsDialog(self.parent_window.settings, self.parent_window)
        if dialog.exec():
            self.parent_window.file_list_left.file_manager.show_hidden = \
                self.parent_window.settings.get_show_hidden_files()
            self.parent_window.file_list_left.file_manager.show_system = \
                self.parent_window.settings.get_show_system_files()
            self.parent_window.file_list_right.file_manager.show_hidden = \
                self.parent_window.settings.get_show_hidden_files()
            self.parent_window.file_list_right.file_manager.show_system = \
                self.parent_window.settings.get_show_system_files()
            self.refresh()
    
    def refresh(self) -> None:
        """Refresh the current directory."""
        if not self.parent_window:
            return
        
        self.parent_window.file_list_left.refresh()
        self.parent_window.file_list_right.refresh()
        if hasattr(self.parent_window, 'navigation_handler'):
            self.parent_window.navigation_handler._update_status_bar('left')
            self.parent_window.navigation_handler._update_status_bar('right')
        self.refresh_requested.emit()
    
    def toggle_hidden_files(self, checked: bool) -> None:
        """Toggle hidden files visibility."""
        if not self.parent_window:
            return
        
        self.parent_window.settings.set_show_hidden_files(checked)
        self.parent_window.file_list_left.file_manager.show_hidden = checked
        self.parent_window.file_list_right.file_manager.show_hidden = checked
        self.refresh()
    
    def toggle_system_files(self, checked: bool) -> None:
        """Toggle system files visibility."""
        if not self.parent_window:
            return
        
        self.parent_window.settings.set_show_system_files(checked)
        self.parent_window.file_list_left.file_manager.show_system = checked
        self.parent_window.file_list_right.file_manager.show_system = checked
        self.refresh()
    
    def toggle_preview_pane(self, checked: bool) -> None:
        """Toggle preview pane visibility."""
        if not self.parent_window:
            return
        
        self.parent_window.toggle_preview_pane(checked)
    
    def install_context_menu(self) -> None:
        """Install Windows context menu integration."""
        if not self.parent_window:
            return
        
        from src.winapi.context_menu import ContextMenuIntegration
        
        reply = QMessageBox.question(
            self.parent_window,
            "Install Context Menu",
            "Install context menu for directories?\n\n"
            "This will add 'Open with Python Explorer' to the right-click menu.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if ContextMenuIntegration.register_directory_context_menu(admin=False):
                QMessageBox.information(
                    self.parent_window,
                    "Success",
                    "Context menu installed successfully!"
                )
            else:
                QMessageBox.warning(
                    self.parent_window,
                    "Error",
                    "Failed to install context menu. Try running as administrator."
                )
    
    def show_about(self) -> None:
        """Show about dialog."""
        if not self.parent_window:
            return
        
        QMessageBox.about(
            self.parent_window,
            "About Python Windows Explorer",
            "Python Windows Explorer v0.1.0\n\n"
            "A fast file browser for Windows built with Python and PyQt6.\n\n"
            "© 2025 TheN3RO"
        )