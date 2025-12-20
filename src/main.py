"""
Main application entry point.
"""
import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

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
    
    # Check for command line arguments (path from context menu)
    initial_path = None
    if len(sys.argv) > 1:
        arg_path = sys.argv[1]
        path = Path(arg_path)
        if path.exists():
            initial_path = path
    
    # Create and show main window
    window = MainWindow(initial_path)
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
