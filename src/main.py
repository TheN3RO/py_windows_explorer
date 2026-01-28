"""
Main application entry point.
"""

import sys
from pathlib import Path

from PyQt6.QtCore import QSharedMemory, Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtNetwork import QLocalServer
from PyQt6.QtWidgets import QApplication, QDialog

try:
    import keyboard

    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False

from src.config.themes import Themes
from src.ui.dialogs.pane_choice_dialog import PaneChoiceDialog
from src.ui.main_window import MainWindow
from src.utils import SERVER_NAME, get_asset_path, send_to_running_instance


def main():
    """
    Launch the application with single-instance IPC and optional hotkey support.

    Initializes the Qt application, applies theming, parses startup arguments,
    enforces a single running instance, and wires IPC to open paths in panes.

    Args:
        None

    Returns:
        None
    """
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Python Explorer")
    app.setOrganizationName("TheN3RO")

    icon_path = get_asset_path("appicon.ico")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    themes = Themes()
    themes.set_theme("dark")
    app.setStyleSheet(themes.generate_stylesheet())

    initial_path = None
    start_minimized = False

    for arg in sys.argv[1:]:
        if arg == "--minimized":
            start_minimized = True
        else:
            path = Path(arg)
            if path.exists():
                initial_path = path

    shared_memory = QSharedMemory("PythonExplorerSingleInstance")
    if not shared_memory.create(1):
        if initial_path:
            dialog = PaneChoiceDialog(initial_path)
            if dialog.exec() == QDialog.DialogCode.Accepted and dialog.chosen_pane:
                send_to_running_instance(initial_path, dialog.chosen_pane)
        else:
            send_to_running_instance(Path.home(), "focus_only")
        sys.exit(0)

    window = MainWindow(initial_path, themes)

    local_server = QLocalServer()
    local_server.removeServer(SERVER_NAME)
    local_server.listen(SERVER_NAME)

    def handle_new_connection():
        """
        Handle IPC messages from other instances and open paths as needed.

        Args:
            None

        Returns:
            None
        """
        client = local_server.nextPendingConnection()
        if client:
            client.waitForReadyRead(1000)
            data = client.readAll().data().decode("utf-8")
            client.disconnectFromServer()

            if data:
                parts = data.split("|", 1)
                if len(parts) == 2:
                    pane, path_str = parts
                    if pane == "focus_only":
                        window.show_window_signal.emit()
                    else:
                        path = Path(path_str)
                        if path.exists():
                            window.open_path_in_pane(path, pane)
                        window.show_window_signal.emit()

    local_server.newConnection.connect(handle_new_connection)

    if start_minimized:
        window.hide()
    else:
        window.show()

    if KEYBOARD_AVAILABLE:

        def on_hotkey_pressed():
            """
            Emit a signal to restore the window from the global hotkey handler.

            Args:
                None

            Returns:
                None
            """
            window.show_window_signal.emit()

        try:
            keyboard.add_hotkey("windows+y", on_hotkey_pressed, suppress=False)
        except Exception as e:
            print(f"Warning: Could not register global hotkey: {e}")
    else:
        print("Warning: 'keyboard' library not available. Global hotkey disabled.")

    exit_code = app.exec()

    local_server.close()
    if KEYBOARD_AVAILABLE:
        try:
            keyboard.unhook_all()
        except Exception:
            pass

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
