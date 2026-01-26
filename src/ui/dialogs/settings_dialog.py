"""
Settings dialog for managing application preferences.
"""
from pathlib import Path
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QGroupBox, QCheckBox, QPushButton, QLabel, QListWidget,
    QLineEdit, QFileDialog, QMessageBox, QListWidgetItem, QFormLayout
)
from PyQt6.QtCore import Qt

from src.config.settings import Settings


class SettingsDialog(QDialog):
    """Dialog for editing application settings."""
    
    def __init__(self, settings: Settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle("Settings")
        self.setMinimumSize(600, 400)
        
        self._setup_ui()
        self._load_settings()
    
    def _setup_ui(self) -> None:
        """Setup the user interface."""
        layout = QVBoxLayout(self)
        
        # Tab widget
        tabs = QTabWidget()
        tabs.addTab(self._create_general_tab(), "General")
        tabs.addTab(self._create_editors_tab(), "Editors")
        tabs.addTab(self._create_display_tab(), "Display")
        layout.addWidget(tabs)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.btn_ok = QPushButton("OK")
        self.btn_ok.clicked.connect(self.accept)
        button_layout.addWidget(self.btn_ok)
        
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)
        button_layout.addWidget(self.btn_cancel)
        
        self.btn_apply = QPushButton("Apply")
        self.btn_apply.clicked.connect(self._apply_settings)
        button_layout.addWidget(self.btn_apply)
        
        layout.addLayout(button_layout)
    
    def _create_general_tab(self) -> QWidget:
        """Create the general settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # File operations group
        file_group = QGroupBox("File Operations")
        file_layout = QVBoxLayout(file_group)
        
        self.check_confirm_delete = QCheckBox("Confirm before deleting files")
        self.check_confirm_delete.setChecked(True)
        file_layout.addWidget(self.check_confirm_delete)
        
        self.check_auto_select_editor = QCheckBox("Automatically select first matching editor")
        self.check_auto_select_editor.setToolTip(
            "When enabled, files will open with the first registered editor.\n"
            "When disabled, you'll be prompted to choose an editor."
        )
        file_layout.addWidget(self.check_auto_select_editor)
        
        layout.addWidget(file_group)
        layout.addStretch()
        
        return widget
    
    def _create_editors_tab(self) -> QWidget:
        """Create the editors settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Editors list
        layout.addWidget(QLabel("Custom Editors:"))
        
        self.editors_list = QListWidget()
        layout.addWidget(self.editors_list)
        
        # Editor buttons
        button_layout = QHBoxLayout()
        
        self.btn_add_editor = QPushButton("Add Editor...")
        self.btn_add_editor.clicked.connect(self._add_editor)
        button_layout.addWidget(self.btn_add_editor)
        
        self.btn_edit_editor = QPushButton("Edit...")
        self.btn_edit_editor.clicked.connect(self._edit_editor)
        button_layout.addWidget(self.btn_edit_editor)
        
        self.btn_remove_editor = QPushButton("Remove")
        self.btn_remove_editor.clicked.connect(self._remove_editor)
        button_layout.addWidget(self.btn_remove_editor)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        return widget
    
    def _create_display_tab(self) -> QWidget:
        """Create the display settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Display group
        display_group = QGroupBox("Display Options")
        display_layout = QVBoxLayout(display_group)
        
        self.check_show_hidden = QCheckBox("Show hidden files")
        display_layout.addWidget(self.check_show_hidden)
        
        self.check_show_system = QCheckBox("Show system files")
        display_layout.addWidget(self.check_show_system)
        
        self.check_folders_first = QCheckBox("Always show folders first")
        display_layout.addWidget(self.check_folders_first)
        
        layout.addWidget(display_group)
        layout.addStretch()
        
        return widget
    
    def _load_settings(self) -> None:
        """Load current settings into UI."""
        # General settings
        self.check_auto_select_editor.setChecked(self.settings.get_auto_select_editor())
        
        # Display settings
        self.check_show_hidden.setChecked(self.settings.get_show_hidden_files())
        self.check_show_system.setChecked(self.settings.get_show_system_files())
        
        sort_settings = self.settings.get_sort_settings()
        self.check_folders_first.setChecked(sort_settings.get("folders_first", True))
        
        # Load editors
        self._refresh_editors_list()
    
    def _refresh_editors_list(self) -> None:
        """Refresh the editors list."""
        self.editors_list.clear()
        editors = self.settings.get_editors()
        associations = self.settings.get_editor_associations()
        
        for name, path in editors.items():
            extensions = associations.get(name, [])
            ext_str = ", ".join(extensions) if extensions else "All files"
            item_text = f"{name} ({ext_str}) - {path}"
            
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, name)
            self.editors_list.addItem(item)
    
    def _add_editor(self) -> None:
        """Add a new editor."""
        dialog = EditorDialog(self)
        if dialog.exec():
            name, path, extensions = dialog.get_values()
            self.settings.add_editor(name, path, extensions)
            self._refresh_editors_list()
    
    def _edit_editor(self) -> None:
        """Edit selected editor."""
        current_item = self.editors_list.currentItem()
        if not current_item:
            return
        
        editor_name = current_item.data(Qt.ItemDataRole.UserRole)
        editors = self.settings.get_editors()
        associations = self.settings.get_editor_associations()
        
        dialog = EditorDialog(self)
        dialog.set_values(
            editor_name,
            editors.get(editor_name, ""),
            associations.get(editor_name, [])
        )
        
        if dialog.exec():
            # Remove old editor
            self.settings.remove_editor(editor_name)
            # Add updated editor
            name, path, extensions = dialog.get_values()
            self.settings.add_editor(name, path, extensions)
            self._refresh_editors_list()
    
    def _remove_editor(self) -> None:
        """Remove selected editor."""
        current_item = self.editors_list.currentItem()
        if not current_item:
            return
        
        editor_name = current_item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self,
            "Confirm Remove",
            f"Remove editor '{editor_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.settings.remove_editor(editor_name)
            self._refresh_editors_list()
    
    def _apply_settings(self) -> None:
        """Apply settings without closing."""
        self._save_settings()
    
    def _save_settings(self) -> None:
        """Save all settings."""
        # General settings
        self.settings.set_auto_select_editor(self.check_auto_select_editor.isChecked())
        
        # Display settings
        self.settings.set_show_hidden_files(self.check_show_hidden.isChecked())
        self.settings.set_show_system_files(self.check_show_system.isChecked())
        
        # Sort settings
        sort_settings = self.settings.get_sort_settings()
        self.settings.set_sort_settings(
            sort_settings['criteria'],
            sort_settings['order'],
            self.check_folders_first.isChecked()
        )
        
        # Save to file
        self.settings.save()
    
    def accept(self) -> None:
        """Save and close."""
        self._save_settings()
        super().accept()


class EditorDialog(QDialog):
    """Dialog for adding/editing an editor."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Editor Settings")
        self.setMinimumWidth(500)
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Setup the user interface."""
        layout = QVBoxLayout(self)
        
        # Form layout
        form_layout = QFormLayout()
        
        self.edit_name = QLineEdit()
        self.edit_name.setPlaceholderText("e.g., Notepad++")
        form_layout.addRow("Name:", self.edit_name)
        
        # Executable path
        path_layout = QHBoxLayout()
        self.edit_path = QLineEdit()
        self.edit_path.setPlaceholderText("Path to executable...")
        path_layout.addWidget(self.edit_path)
        
        self.btn_browse = QPushButton("Browse...")
        self.btn_browse.clicked.connect(self._browse_executable)
        path_layout.addWidget(self.btn_browse)
        
        form_layout.addRow("Executable:", path_layout)
        
        self.edit_extensions = QLineEdit()
        self.edit_extensions.setPlaceholderText("e.g., .txt, .py, .js (or * for all)")
        form_layout.addRow("File Extensions:", self.edit_extensions)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.btn_ok = QPushButton("OK")
        self.btn_ok.clicked.connect(self.accept)
        button_layout.addWidget(self.btn_ok)
        
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)
        button_layout.addWidget(self.btn_cancel)
        
        layout.addLayout(button_layout)
    
    def _browse_executable(self) -> None:
        """Browse for executable file."""
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Executable",
            "",
            "Executables (*.exe);;All Files (*.*)"
        )
        if path:
            self.edit_path.setText(path)
    
    def get_values(self) -> tuple:
        """Get the entered values."""
        name = self.edit_name.text().strip()
        path = self.edit_path.text().strip()
        extensions_text = self.edit_extensions.text().strip()
        
        # Parse extensions
        extensions = []
        if extensions_text and extensions_text != "*":
            extensions = [
                ext.strip() for ext in extensions_text.split(',')
                if ext.strip()
            ]
        
        return name, path, extensions
    
    def set_values(self, name: str, path: str, extensions: list) -> None:
        """Set the dialog values."""
        self.edit_name.setText(name)
        self.edit_path.setText(path)
        self.edit_extensions.setText(", ".join(extensions))
    
    def accept(self) -> None:
        """Validate and accept."""
        name, path, _ = self.get_values()
        
        if not name:
            QMessageBox.warning(self, "Invalid Input", "Please enter an editor name.")
            return
        
        if not path or not Path(path).exists():
            QMessageBox.warning(self, "Invalid Input", "Please select a valid executable.")
            return
        
        super().accept()
