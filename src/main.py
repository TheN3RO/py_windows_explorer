"""
Main application entry point.
"""
import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from src.config.themes import Themes
from src.ui.main_window import MainWindow


def main():
    """Main application entry point."""
    # Enable High DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setApplicationName("Python Windows Explorer")
    app.setOrganizationName("TheN3RO")
    
    # Initialize and apply theme
    themes = Themes()
    themes.set_theme("dark")  # Use dark theme
    app.setStyleSheet(themes.generate_stylesheet())
    
    # Check for command line arguments (path from context menu)
    initial_path = None
    if len(sys.argv) > 1:
        arg_path = sys.argv[1]
        path = Path(arg_path)
        if path.exists():
            initial_path = path
    
    # Create and show main window
    window = MainWindow(initial_path, themes)
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
