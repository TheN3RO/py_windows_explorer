"""
Dialog for choosing which pane to open a folder in.
"""

from pathlib import Path

from PyQt6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout


class PaneChoiceDialog(QDialog):
    """
    Dialog to ask the user which pane should open a folder.

    Attributes:
        chosen_pane: Selected pane identifier or None
    """

    def __init__(self, path: Path, parent=None):
        """
        Initialize the pane choice dialog.

        Args:
            path: Folder path to display
            parent: Optional parent widget

        Returns:
            None
        """
        super().__init__(parent)
        self.setWindowTitle("Open in Python Explorer")
        self.setMinimumWidth(350)
        self.chosen_pane = None

        layout = QVBoxLayout(self)

        label = QLabel(f"Open folder in which pane?\n\n{path}")
        label.setWordWrap(True)
        layout.addWidget(label)

        button_layout = QHBoxLayout()

        left_btn = QPushButton("Left Pane")
        left_btn.clicked.connect(lambda: self._choose("left"))
        button_layout.addWidget(left_btn)

        right_btn = QPushButton("Right Pane")
        right_btn.clicked.connect(lambda: self._choose("right"))
        button_layout.addWidget(right_btn)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        layout.addLayout(button_layout)

    def _choose(self, pane: str):
        """
        Store the selected pane and accept the dialog.

        Args:
            pane: Selected pane identifier

        Returns:
            None
        """
        self.chosen_pane = pane
        self.accept()
