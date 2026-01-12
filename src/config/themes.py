import json
import os
from pathlib import Path
from typing import Optional


class Themes:
    """Manages application themes and color preferences."""

    DEFAULT_THEMES = {
        "light": {
            "primary": "#2d2d2d",
            "secondary": "#3c3c3c",
            "accent": "#0078D7",
            "text": "#000000",
            "text_secondary": "#555555",
            "highlight": "#0078D7",
            "hover": "#E5E5E5",
            "select": "#C7E0F4",
            "focus": "#0078D4",
            "background": "#FFFFFF",
            "background_alt": "#F5F5F5",
            "foreground": "#FAFAFA",
            "border": "#CCCCCC",
            "menu_hover": "#E5E5E5",
            "statusbar_bg": "#F0F0F0",
            "scrollbar_handle": "#C0C0C0"
        },
        "dark": {
            "primary": "#2d2d2d",
            "secondary": "#3c3c3c",
            "accent": "#0078D7",
            "text": "#ffffff",
            "text_secondary": "#aaaaaa",
            "highlight": "#005a9e",
            "hover": "#3e3e3e",
            "select": "#0063b1",
            "focus": "#0078D4",
            "background": "#1e1e1e",
            "background_alt": "#252526",
            "foreground": "#313131",
            "foreground_alt": "#b1b1b1",
            "border": "#3c3c3c",
            "menu_hover": "#3e3e3e",
            "statusbar_bg": "#007ACC",
            "scrollbar_handle": "#5a5a5a"
        }
    }

    def __init__(self, themes_path: Optional[Path] = None):
        """
        Initialize themes manager.

        Args:
            themes_path: Path to themes file. If None, uses default location
        """
        if themes_path is None:
            # Use AppData/Local for Windows
            appdata = Path(os.environ.get('LOCALAPPDATA', '~')).expanduser()
            config_dir = appdata / 'PyWindowsExplorer'
            config_dir.mkdir(parents=True, exist_ok=True)
            themes_path = config_dir / 'themes.json'

        self.themes_path = themes_path
        self.themes = self.DEFAULT_THEMES.copy()
        self.current_theme = "dark"  # Default theme
        self.load()

    def get_theme(self, theme_name: str = None) -> dict:
        """Get a theme by name. Returns current theme if no name specified."""
        if theme_name is None:
            theme_name = self.current_theme
        return self.themes.get(theme_name, self.themes["dark"])

    def set_theme(self, theme_name: str) -> None:
        """Set the current theme."""
        if theme_name in self.themes:
            self.current_theme = theme_name

    def get_color(self, color_name: str) -> str:
        """Get a specific color from the current theme."""
        theme = self.get_theme()
        return theme.get(color_name, "#ffffff")

    def generate_stylesheet(self) -> str:
        """Generate additional stylesheet to enhance the application theme."""
        t = self.get_theme()
        
        return f"""
            /* Status Bar */
            QStatusBar {{
                background-color: {t['statusbar_bg']};
                color: white;
            }}
            
            /* Tree Widget Sidebar */
            QTreeWidget#sidebar {{
                border: 2px solid {t['border']};
                margin: 3px 0;
                padding: 2px;       
                border-radius: 5px;         
            }}
            
            /* Toolbar */
            QToolBar {{
                border: 1px solid {t['border']};
                border-radius: 5px;
                spacing: 3px;
                margin: 5px;
            }}
            QLabel#toolbar-separator {{
                background-color: {t['border']};
                max-width: 1px;
                min-width: 1px;
                margin: 0 5px;
            }}

            /* Toolbar Buttons */
            QToolBar QPushButton {{
                border: none;
                padding: 0px;
                margin: 0px;
                border-radius: 4px;
                background-color: transparent;
            }}
            
            QToolBar QPushButton:hover {{
                background-color: {t['hover']};
            }}
            
            QToolBar QPushButton:checked {{
                background-color: {t['accent']};
                border-radius: 4px;
            }}
            
            QToolBar QPushButton:checked:hover {{
                background-color: {t['highlight']};
            }}
            
            QToolBar QPushButton:disabled {{
                opacity: 0.4;
            }}
        """

    def generate_active_pane_style(self) -> str:
        """Generate style for the active pane border."""
        t = self.get_theme()
        return f"QTreeWidget {{ border: 2px solid {t['focus']}; }}"


    def load(self) -> bool:
        """
        Load themes from file.

        Returns:
            True if successful, False otherwise
        """
        try:
            if self.themes_path.exists():
                with open(self.themes_path, 'r', encoding='utf-8') as f:
                    loaded_themes = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    self.themes = {**self.DEFAULT_THEMES, **loaded_themes}
            return True
        except (IOError, json.JSONDecodeError):
            return False