"""
Dialog for choosing which pane to open a folder in.
"""
from pathlib import Path
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QHBoxLayout, QPushButton


class PaneChoiceDialog(QDialog):
    """Dialog to ask user which pane to open the path in."""
    
    def __init__(self, path: Path, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Open in Python Explorer")
        self.setMinimumWidth(350)
        self.chosen_pane = None
        
        layout = QVBoxLayout(self)
        
        # Message
        label = QLabel(f"Open folder in which pane?\n\n{path}")
        label.setWordWrap(True)
        layout.addWidget(label)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        left_btn = QPushButton("Left Pane")
        left_btn.clicked.connect(lambda: self._choose('left'))
        button_layout.addWidget(left_btn)
        
        right_btn = QPushButton("Right Pane")
        right_btn.clicked.connect(lambda: self._choose('right'))
        button_layout.addWidget(right_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _choose(self, pane: str):
        self.chosen_pane = pane
        self.accept()
