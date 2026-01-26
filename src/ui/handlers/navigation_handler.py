"""
Navigation handler for managing navigation history and directory traversal.
"""
from pathlib import Path
from typing import List, Tuple, TYPE_CHECKING
from PyQt6.QtWidgets import QMessageBox

if TYPE_CHECKING:
    from src.ui.main_window import MainWindow


class NavigationHandler:
    """Handles navigation operations and history management."""
    
    def __init__(self, window: 'MainWindow'):
        self.window = window
        self.navigation_history: List[Tuple[str, Path]] = []
        self.history_index = -1
    
    def navigate_to(self, path: Path, pane: str = 'left', add_to_history: bool = True) -> None:
        """Navigate to a specific directory in the specified pane."""
        if path.is_file():
            path = path.parent
        
        file_list = self.window.pane_manager.get_file_list(pane)
        address_bar = self.window.pane_manager.get_address_bar(pane)
        
        file_list.set_path(path)
        self.window.pane_manager.set_current_path(pane, path)
        address_bar.setText(str(path))
        
        # Save last path for the specific pane
        self.window.settings.set_last_path(str(path), pane)
        
        self.window.settings.add_recent_folder(str(path))
        self.window.settings.save()
        self.window.sidebar.refresh()
        
        if add_to_history:
            self._add_to_history(pane, path)
        
        self._update_status_bar(pane)
    
    def go_back(self) -> None:
        """Go back in navigation history."""
        if self.history_index > 0:
            self.history_index -= 1
            pane, path = self.navigation_history[self.history_index]
            self.window.pane_manager.active_pane = pane
            self.navigate_to(path, pane, add_to_history=False)
            self._update_navigation_buttons()
    
    def go_forward(self) -> None:
        """Go forward in navigation history."""
        if self.history_index < len(self.navigation_history) - 1:
            self.history_index += 1
            pane, path = self.navigation_history[self.history_index]
            self.window.pane_manager.active_pane = pane
            self.navigate_to(path, pane, add_to_history=False)
            self._update_navigation_buttons()
    
    def go_up(self, pane: str) -> None:
        """Go to parent directory."""
        current_path = self.window.pane_manager.get_current_path(pane)
        parent = current_path.parent
        if parent and parent != current_path:
            self.navigate_to(parent, pane)
    
    def navigate_from_address_bar(self, pane: str) -> None:
        """Navigate to path entered in address bar."""
        address_bar = self.window.pane_manager.get_address_bar(pane)
        path_text = address_bar.text().strip()
        if path_text:
            path = Path(path_text)
            if path.exists():
                self.navigate_to(path, pane)
            else:
                QMessageBox.warning(self.window, "Invalid Path", 
                                   f"Path does not exist: {path_text}")
    
    def _add_to_history(self, pane: str, path: Path) -> None:
        """Add a navigation entry to history."""
        if self.history_index < len(self.navigation_history) - 1:
            self.navigation_history = self.navigation_history[:self.history_index + 1]
        
        self.navigation_history.append((pane, path))
        self.history_index = len(self.navigation_history) - 1
        
        self._update_navigation_buttons()
    
    def _update_navigation_buttons(self) -> None:
        """Update the enabled state of navigation buttons."""
        if hasattr(self.window, 'toolbar'):
            self.window.toolbar.btn_back.setEnabled(self.history_index > 0)
            self.window.toolbar.btn_forward.setEnabled(self.history_index < len(self.navigation_history) - 1)
    
    def _update_status_bar(self, pane: str) -> None:
        """Update status bar with item count."""
        file_list = self.window.pane_manager.get_file_list(pane)
        pane_names = {
            'sidebar': 'Sidebar',
            'left': 'Left Pane',
            'right': 'Right Pane'
        }
        self.window.status_bar.showMessage(
            f"Active: {pane_names[self.window.pane_manager.active_pane]} | "
            f"[{pane.upper()}] {len(file_list.current_items)} items | "
            f"Use Ctrl+Left/Right to switch panes"
        )
