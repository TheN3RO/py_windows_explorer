"""Utility functions for resource loading, especially for PyInstaller bundled apps."""

import sys
from pathlib import Path

from PyQt6.QtNetwork import QLocalSocket

SERVER_NAME = "PythonExplorerIPC"


def send_to_running_instance(path: Path, pane: str) -> bool:
    """
    Send a path to the already running instance via IPC.

    Args:
        path: Path to send to the existing instance
        pane: Target pane identifier

    Returns:
        True if the message was sent successfully, False otherwise
    """
    socket = QLocalSocket()
    socket.connectToServer(SERVER_NAME)

    if socket.waitForConnected(1000):
        message = f"{pane}|{path}"
        socket.write(message.encode("utf-8"))
        socket.waitForBytesWritten(1000)
        socket.disconnectFromServer()
        return True
    return False


def get_asset_path(asset_relative_path: str) -> Path:
    """
    Resolve an asset path for both development and bundled execution.

    Args:
        asset_relative_path: Path relative to the assets folder (e.g., "icon/cut.png")

    Returns:
        Path object pointing to the asset file
    """
    if getattr(sys, "frozen", False):
        base_path = Path(sys._MEIPASS) / "assets"
    else:
        base_path = Path(__file__).parent / "assets"

    return base_path / asset_relative_path
