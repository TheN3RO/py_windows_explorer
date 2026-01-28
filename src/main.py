"""
Main application entry point.
"""
import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False

from src.config.themes import Themes
from src.config.settings import Settings
from src.ui.main_window import MainWindow


def main():
    """Main application entry point."""
    # Enable High DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setApplicationName("PyWindowsExplorer")
    app.setOrganizationName("TheN3RO")
    
    # Set application icon
    icon_path = Path(__file__).parent / "assets" / "appicon.ico"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    # Initialize and apply theme
    themes = Themes()
    themes.set_theme("dark")  # Use dark theme
    app.setStyleSheet(themes.generate_stylesheet())
    
    # Check for command line arguments (path from context menu or --minimized flag)
    initial_path = None
    start_minimized = False
    
    for i, arg in enumerate(sys.argv[1:], 1):
        if arg == "--minimized":
            start_minimized = True
        else:
            path = Path(arg)
            if path.exists():
                initial_path = path
    
    # Check if started at Windows startup
    settings = Settings()
    if not start_minimized and settings.get_run_at_startup():
        # If run_at_startup is enabled and no explicit minimized flag, check if launched from startup
        # We'll assume startup launches are meant to be minimized
        # This can be detected by checking if there are minimal args
        if len(sys.argv) == 1 or (len(sys.argv) == 2 and sys.argv[1].endswith("main.py")):
            start_minimized = True
    
    # Create main window
    window = MainWindow(initial_path, themes)
    
    # Show window (or hide to tray if started minimized)
    if start_minimized:
        # Start hidden (in system tray)
        window.hide()
    else:
        window.show()
    
    # Setup global hotkey (Windows+Y) to restore window
    if KEYBOARD_AVAILABLE:
        def on_hotkey_pressed():
            """Callback when Win+Y is pressed - emit signal for thread-safe GUI update."""
            # Emit signal to safely communicate with main GUI thread
            window.show_window_signal.emit()
        
        try:
            # Register global hotkey: Windows + Y
            keyboard.add_hotkey('windows+y', on_hotkey_pressed, suppress=False)
        except Exception as e:
            print(f"Warning: Could not register global hotkey: {e}")
    else:
        print("Warning: 'keyboard' library not available. Global hotkey disabled.")
    
    exit_code = app.exec()
    
    # Cleanup hotkey on exit
    if KEYBOARD_AVAILABLE:
        try:
            keyboard.unhook_all()
        except Exception:
            pass
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
