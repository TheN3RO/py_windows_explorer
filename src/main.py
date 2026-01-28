"""
Main application entry point.
"""
import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QDialog
from PyQt6.QtCore import Qt, QSharedMemory
from PyQt6.QtGui import QIcon
from PyQt6.QtNetwork import QLocalServer, QLocalSocket

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False

from src.config.themes import Themes
from src.ui.main_window import MainWindow
from src.ui.dialogs.pane_choice_dialog import PaneChoiceDialog
from src.utils import get_asset_path, send_to_running_instance, SERVER_NAME


def main():
    """Main application entry point."""
    # Enable High DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setApplicationName("Python Explorer")
    app.setOrganizationName("TheN3RO")
    
    # Set application icon early for dialogs
    icon_path = get_asset_path("appicon.ico")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    
    # Apply theme early for dialogs
    themes = Themes()
    themes.set_theme("dark")
    app.setStyleSheet(themes.generate_stylesheet())
    
    # Parse command line arguments first
    initial_path = None
    start_minimized = False
    
    for arg in sys.argv[1:]:
        if arg == "--minimized":
            start_minimized = True
        else:
            path = Path(arg)
            if path.exists():
                initial_path = path
    
    # Single instance check using shared memory
    shared_memory = QSharedMemory("PythonExplorerSingleInstance")
    if not shared_memory.create(1):
        # Another instance is already running
        if initial_path:
            # Ask user which pane to open the path in
            dialog = PaneChoiceDialog(initial_path)
            if dialog.exec() == QDialog.DialogCode.Accepted and dialog.chosen_pane:
                send_to_running_instance(initial_path, dialog.chosen_pane)
        else:
            # No path provided, just bring existing instance to front
            send_to_running_instance(Path.home(), "focus_only")
        sys.exit(0)
    
    # Create main window
    window = MainWindow(initial_path, themes)
    
    # Setup IPC server to receive messages from other instances
    local_server = QLocalServer()
    local_server.removeServer(SERVER_NAME)  # Clean up any stale server
    local_server.listen(SERVER_NAME)
    
    def handle_new_connection():
        """Handle incoming connection from another instance."""
        client = local_server.nextPendingConnection()
        if client:
            client.waitForReadyRead(1000)
            data = client.readAll().data().decode('utf-8')
            client.disconnectFromServer()
            
            if data:
                parts = data.split('|', 1)
                if len(parts) == 2:
                    pane, path_str = parts
                    if pane == "focus_only":
                        # Just bring window to front
                        window.show_window_signal.emit()
                    else:
                        # Open path in specified pane
                        path = Path(path_str)
                        if path.exists():
                            window.open_path_in_pane(path, pane)
                        window.show_window_signal.emit()
    
    local_server.newConnection.connect(handle_new_connection)
    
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
    
    # Cleanup
    local_server.close()
    if KEYBOARD_AVAILABLE:
        try:
            keyboard.unhook_all()
        except Exception:
            pass
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
