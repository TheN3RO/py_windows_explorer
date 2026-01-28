"""Utility functions for resource loading, especially for PyInstaller bundled apps."""
import sys
from pathlib import Path
from PyQt6.QtNetwork import QLocalSocket


SERVER_NAME = "PythonExplorerIPC"


def send_to_running_instance(path: Path, pane: str) -> bool:
    """Send a path to the already running instance via IPC."""
    socket = QLocalSocket()
    socket.connectToServer(SERVER_NAME)
    
    if socket.waitForConnected(1000):
        message = f"{pane}|{path}"
        socket.write(message.encode('utf-8'))
        socket.waitForBytesWritten(1000)
        socket.disconnectFromServer()
        return True
    return False


def get_asset_path(asset_relative_path: str) -> Path:
    """
    Get the correct path to an asset file, works both in development and in PyInstaller bundle.
    
    Args:
        asset_relative_path: Path relative to the assets folder (e.g., "icon/cut.png")
    
    Returns:
        Path object pointing to the asset file
    
    Example:
        >>> path = get_asset_path("icon/cut.png")
        >>> # Works in development and in PyInstaller bundle
    """
    if getattr(sys, 'frozen', False):
        # Running as PyInstaller bundle
        base_path = Path(sys._MEIPASS) / "assets"
    else:
        # Running as normal Python script
        base_path = Path(__file__).parent / "assets"
    
    return base_path / asset_relative_path
