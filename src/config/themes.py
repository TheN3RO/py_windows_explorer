import json
import os
from pathlib import Path


class Themes:
    """
    Manage application themes and color preferences.

    Loads theme definitions from disk, provides lookup helpers, and generates
    Qt stylesheet fragments for the active theme.

    Attributes:
        themes_path: Path to the themes JSON file
        themes: Mapping of theme names to color definitions
        current_theme: Active theme name
    """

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
            "border_alt": "#E5E5E5",
            "statusbar_bg": "#F0F0F0",
            "scrollbar_handle": "#C0C0C0",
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
            "border_alt": "#353535",
            "statusbar_bg": "#007ACC",
            "scrollbar_handle": "#5a5a5a",
        },
    }

    def __init__(self, themes_path: Path | None = None):
        """
        Initialize the themes manager and load saved themes.

        Args:
            themes_path: Path to themes file. If None, uses default location

        Returns:
            None
        """
        if themes_path is None:
            appdata = Path(os.environ.get("LOCALAPPDATA", "~")).expanduser()
            config_dir = appdata / "PyWindowsExplorer"
            config_dir.mkdir(parents=True, exist_ok=True)
            themes_path = config_dir / "themes.json"

        self.themes_path = themes_path
        self.themes = self.DEFAULT_THEMES.copy()
        self.current_theme = "dark"  # Default theme
        self.load()

    def get_theme(self, theme_name: str = None) -> dict:
        """
        Get a theme by name or return the current theme.

        Args:
            theme_name: Theme name to retrieve. If None, uses current theme

        Returns:
            Theme definition mapping
        """
        if theme_name is None:
            theme_name = self.current_theme
        return self.themes.get(theme_name, self.themes["dark"])

    def set_theme(self, theme_name: str) -> None:
        """
        Set the current theme if it exists.

        Args:
            theme_name: Theme name to set as current

        Returns:
            None
        """
        if theme_name in self.themes:
            self.current_theme = theme_name

    def get_color(self, color_name: str) -> str:
        """
        Get a specific color from the current theme.

        Args:
            color_name: Color key to retrieve

        Returns:
            Hex color string
        """
        theme = self.get_theme()
        return theme.get(color_name, "#ffffff")

    def generate_stylesheet(self) -> str:
        """
        Generate a stylesheet fragment for the active theme.

        Args:
            None

        Returns:
            Qt stylesheet string
        """
        t = self.get_theme()

        return f"""
            QStatusBar {{
                background-color: {t['statusbar_bg']};
                color: white;
            }}

            QTreeWidget#sidebar {{
                border: 2px solid {t['border']};
                margin: 3px 0;
                padding: 2px;
                border-radius: 5px;
            }}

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
        """
        Generate the style used to highlight the active pane.

        Args:
            None

        Returns:
            Qt stylesheet string for active pane borders
        """
        t = self.get_theme()
        return f"QTreeWidget {{ border: 2px solid {t['focus']}; border-radius: 5px; }}"

    def load(self) -> bool:
        """
        Load themes from disk and merge them with defaults.

        Args:
            None

        Returns:
            True if successful, False otherwise
        """
        try:
            if self.themes_path.exists():
                with open(self.themes_path, encoding="utf-8") as f:
                    loaded_themes = json.load(f)
                    self.themes = {**self.DEFAULT_THEMES, **loaded_themes}
            return True
        except (OSError, json.JSONDecodeError):
            return False
