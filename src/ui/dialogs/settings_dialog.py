"""
Settings dialog for managing application preferences.
"""

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from src.config.settings import Settings


class SettingsDialog(QDialog):
    """
    Dialog for editing application settings.

    Attributes:
        settings: Settings manager instance
    """

    def __init__(self, settings: Settings, parent=None):
        """
        Initialize the settings dialog.

        Args:
            settings: Settings manager instance
            parent: Optional parent widget

        Returns:
            None
        """
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle("Settings")
        self.setMinimumSize(600, 400)

        self._setup_ui()
        self._load_settings()

    def _setup_ui(self) -> None:
        """
        Setup the user interface.

        Args:
            None

        Returns:
            None
        """
        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        tabs.addTab(self._create_general_tab(), "General")
        tabs.addTab(self._create_editors_tab(), "Editors")
        tabs.addTab(self._create_display_tab(), "Display")
        tabs.addTab(self._create_shortcuts_tab(), "Shortcuts")
        layout.addWidget(tabs)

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
        """
        Create the general settings tab.

        Args:
            None

        Returns:
            General tab widget
        """
        widget = QWidget()
        layout = QVBoxLayout(widget)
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

        startup_group = QGroupBox("System")
        startup_layout = QVBoxLayout(startup_group)

        self.check_run_at_startup = QCheckBox("Run at Windows startup")
        self.check_run_at_startup.setToolTip(
            "When enabled, the application will start automatically when Windows starts.\n"
            "The app will start minimized to the system tray."
        )
        startup_layout.addWidget(self.check_run_at_startup)

        self.check_show_tray_notification = QCheckBox("Show tray notification when minimizing")
        self.check_show_tray_notification.setToolTip(
            "When enabled, a notification will appear when the application is minimized to the system tray."
        )
        startup_layout.addWidget(self.check_show_tray_notification)
        layout.addWidget(startup_group)
        layout.addStretch()
        return widget

    def _create_editors_tab(self) -> QWidget:
        """
        Create the editors settings tab.

        Args:
            None

        Returns:
            Editors tab widget
        """
        widget = QWidget()
        layout = QVBoxLayout(widget)

        layout.addWidget(QLabel("Custom Editors:"))
        self.editors_list = QListWidget()
        layout.addWidget(self.editors_list)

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
        """
        Create the display settings tab.

        Args:
            None

        Returns:
            Display tab widget
        """
        widget = QWidget()
        layout = QVBoxLayout(widget)

        display_group = QGroupBox("Display Options")
        display_layout = QVBoxLayout(display_group)

        self.check_show_hidden = QCheckBox("Show hidden files")
        display_layout.addWidget(self.check_show_hidden)

        self.check_show_system = QCheckBox("Show system files")
        display_layout.addWidget(self.check_show_system)

        self.check_folders_first = QCheckBox("Always show folders first")
        display_layout.addWidget(self.check_folders_first)

        layout.addWidget(display_group)

        preview_group = QGroupBox("Preview Pane")
        preview_layout = QFormLayout(preview_group)

        self.check_show_preview = QCheckBox("Show preview pane")
        self.check_show_preview.setToolTip(
            "Show a preview panel for text and code files.\n"
            "Toggle with Ctrl+P or from View menu."
        )
        preview_layout.addRow(self.check_show_preview)

        self.check_preview_line_numbers = QCheckBox("Show line numbers")
        self.check_preview_line_numbers.setToolTip(
            "Display line numbers in the preview pane for code and text files."
        )
        preview_layout.addRow(self.check_preview_line_numbers)

        from PyQt6.QtWidgets import QDoubleSpinBox

        self.spin_preview_max_size = QDoubleSpinBox()
        self.spin_preview_max_size.setRange(0.1, 10.0)
        self.spin_preview_max_size.setSingleStep(0.5)
        self.spin_preview_max_size.setSuffix(" MB")
        self.spin_preview_max_size.setToolTip(
            "Maximum file size for preview.\n"
            "Files larger than this will not be previewed to avoid performance issues."
        )
        preview_layout.addRow("Max preview file size:", self.spin_preview_max_size)

        layout.addWidget(preview_group)

        preview_types_group = QGroupBox("Enabled Preview Types")
        preview_types_layout = QVBoxLayout(preview_types_group)

        self.check_preview_text_code = QCheckBox("Text/Code files")
        self.check_preview_text_code.setToolTip(
            "Enable preview for source code and text files.\n"
            "Includes: .py, .js, .ts, .html, .css, .json, .md, .txt, etc."
        )
        preview_types_layout.addWidget(self.check_preview_text_code)

        self.check_preview_images = QCheckBox("Images")
        self.check_preview_images.setToolTip(
            "Enable preview for image files.\n"
            "Includes: .png, .jpg, .jpeg, .gif, .bmp, .webp, etc."
        )
        preview_types_layout.addWidget(self.check_preview_images)

        self.check_preview_documents = QCheckBox("Documents (PDF)")
        self.check_preview_documents.setToolTip(
            "Enable preview for document files.\n" "Includes: .pdf"
        )
        preview_types_layout.addWidget(self.check_preview_documents)

        layout.addWidget(preview_types_group)

        disabled_ext_group = QGroupBox("Disabled File Extensions")
        disabled_ext_layout = QVBoxLayout(disabled_ext_group)

        disabled_ext_label = QLabel("Prevent preview for specific file extensions:")
        disabled_ext_layout.addWidget(disabled_ext_label)

        self.disabled_ext_list = QListWidget()
        self.disabled_ext_list.setMaximumHeight(120)
        disabled_ext_layout.addWidget(self.disabled_ext_list)

        disabled_ext_button_layout = QHBoxLayout()

        self.btn_add_disabled_ext = QPushButton("Add Extension...")
        self.btn_add_disabled_ext.clicked.connect(self._add_disabled_extension)
        disabled_ext_button_layout.addWidget(self.btn_add_disabled_ext)

        self.btn_remove_disabled_ext = QPushButton("Remove")
        self.btn_remove_disabled_ext.clicked.connect(self._remove_disabled_extension)
        disabled_ext_button_layout.addWidget(self.btn_remove_disabled_ext)

        disabled_ext_button_layout.addStretch()
        disabled_ext_layout.addLayout(disabled_ext_button_layout)

        layout.addWidget(disabled_ext_group)
        layout.addStretch()

        return widget

    def _create_shortcuts_tab(self) -> QWidget:
        """
        Create the keyboard shortcuts settings tab.

        Args:
            None

        Returns:
            Shortcuts tab widget
        """
        widget = QWidget()
        layout = QVBoxLayout(widget)

        desc_label = QLabel("Customize keyboard shortcuts for various actions:")
        layout.addWidget(desc_label)

        self.shortcuts_table = QTableWidget()
        self.shortcuts_table.setColumnCount(3)
        self.shortcuts_table.setHorizontalHeaderLabels(["Action", "Shortcut", ""])
        self.shortcuts_table.horizontalHeader().setStretchLastSection(False)
        self.shortcuts_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.shortcuts_table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self.shortcuts_table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self.shortcuts_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.shortcuts_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.shortcuts_table)

        button_layout = QHBoxLayout()

        self.btn_reset_shortcuts = QPushButton("Reset to Defaults")
        self.btn_reset_shortcuts.clicked.connect(self._reset_shortcuts)
        button_layout.addWidget(self.btn_reset_shortcuts)

        button_layout.addStretch()
        layout.addLayout(button_layout)

        return widget

    def _load_shortcuts(self) -> None:
        """
        Load shortcuts into the table.

        Args:
            None

        Returns:
            None
        """
        shortcuts = self.settings.get_shortcuts()
        action_names = {
            "back": "Navigate Back",
            "forward": "Navigate Forward",
            "switch_pane_right": "Switch to Next Pane",
            "switch_pane_left": "Switch to Previous Pane",
            "cut": "Cut",
            "copy": "Copy",
            "paste": "Paste",
            "delete": "Delete",
            "rename": "Rename",
            "new": "New File/Folder",
            "refresh": "Refresh",
            "open_location": "Open Location",
            "settings": "Open Settings",
            "exit": "Exit Application",
        }

        self.shortcuts_table.setRowCount(len(shortcuts))
        row = 0
        for action_id, shortcut_key in sorted(shortcuts.items()):
            action_name = action_names.get(action_id, action_id)
            name_item = QTableWidgetItem(action_name)
            name_item.setData(Qt.ItemDataRole.UserRole, action_id)
            self.shortcuts_table.setItem(row, 0, name_item)
            shortcut_item = QTableWidgetItem(shortcut_key)
            self.shortcuts_table.setItem(row, 1, shortcut_item)
            edit_btn = QPushButton("Change...")
            edit_btn.setProperty("action_id", action_id)
            edit_btn.clicked.connect(
                lambda checked, aid=action_id, r=row: self._edit_shortcut(aid, r)
            )
            self.shortcuts_table.setCellWidget(row, 2, edit_btn)
            row += 1

    def _edit_shortcut(self, action_id: str, row: int) -> None:
        """
        Edit a keyboard shortcut.

        Args:
            action_id: Action identifier for the shortcut
            row: Table row index containing the shortcut

        Returns:
            None
        """
        current_shortcut = self.shortcuts_table.item(row, 1).text()
        action_name = self.shortcuts_table.item(row, 0).text()

        dialog = ShortcutCaptureDialog(action_name, current_shortcut, self)
        if dialog.exec():
            new_shortcut = dialog.get_shortcut()

            if new_shortcut:
                conflict = self._check_shortcut_conflict(action_id, new_shortcut)
                if conflict:
                    reply = QMessageBox.question(
                        self,
                        "Shortcut Conflict",
                        f"This shortcut is already used for '{conflict}'.\n"
                        f"Do you want to replace it?",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    )
                    if reply != QMessageBox.StandardButton.Yes:
                        return

            self.shortcuts_table.item(row, 1).setText(new_shortcut)
            self.settings.set_shortcut(action_id, new_shortcut)

    def _check_shortcut_conflict(self, current_action: str, shortcut: str) -> str:
        """
        Check if a shortcut is already in use by another action.

        Args:
            current_action: Action identifier currently being edited
            shortcut: Shortcut string to check

        Returns:
            Conflicting action name or empty string
        """
        shortcuts = self.settings.get_shortcuts()
        for action_id, action_shortcut in shortcuts.items():
            if action_id != current_action and action_shortcut == shortcut:
                action_names = {
                    "back": "Navigate Back",
                    "forward": "Navigate Forward",
                    "switch_pane_right": "Switch to Next Pane",
                    "switch_pane_left": "Switch to Previous Pane",
                    "cut": "Cut",
                    "copy": "Copy",
                    "paste": "Paste",
                    "delete": "Delete",
                    "rename": "Rename",
                    "new": "New File/Folder",
                    "refresh": "Refresh",
                    "open_location": "Open Location",
                    "settings": "Open Settings",
                    "exit": "Exit Application",
                }
                return action_names.get(action_id, action_id)
        return ""

    def _reset_shortcuts(self) -> None:
        """
        Reset all shortcuts to defaults.

        Args:
            None

        Returns:
            None
        """
        reply = QMessageBox.question(
            self,
            "Reset Shortcuts",
            "Reset all keyboard shortcuts to their default values?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.settings.reset_shortcuts()
            self._load_shortcuts()
            self.settings.save()
            QMessageBox.information(
                self, "Shortcuts Reset", "All keyboard shortcuts have been reset to defaults."
            )

    def _load_settings(self) -> None:
        """
        Load current settings into the UI.

        Args:
            None

        Returns:
            None
        """
        self.check_auto_select_editor.setChecked(self.settings.get_auto_select_editor())
        self.check_run_at_startup.setChecked(self.settings.get_run_at_startup())
        self.check_show_tray_notification.setChecked(self.settings.get_show_tray_notification())

        self.check_show_hidden.setChecked(self.settings.get_show_hidden_files())
        self.check_show_system.setChecked(self.settings.get_show_system_files())

        sort_settings = self.settings.get_sort_settings()
        self.check_folders_first.setChecked(sort_settings.get("folders_first", True))

        self.check_show_preview.setChecked(self.settings.get_preview_pane_visible())
        self.spin_preview_max_size.setValue(self.settings.get_preview_max_size_mb())
        self.check_preview_line_numbers.setChecked(self.settings.get_preview_show_line_numbers())

        enabled_types = self.settings.get_preview_enabled_types()
        self.check_preview_text_code.setChecked(enabled_types.get("text_code", True))
        self.check_preview_images.setChecked(enabled_types.get("images", True))
        self.check_preview_documents.setChecked(enabled_types.get("documents", True))

        self._refresh_disabled_extensions_list()

        self._refresh_editors_list()

        self._load_shortcuts()

    def _refresh_editors_list(self) -> None:
        """
        Refresh the editors list.

        Args:
            None

        Returns:
            None
        """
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
        """
        Add a new editor.

        Args:
            None

        Returns:
            None
        """
        dialog = EditorDialog(self)
        if dialog.exec():
            name, path, extensions = dialog.get_values()
            self.settings.add_editor(name, path, extensions)
            self._refresh_editors_list()

    def _edit_editor(self) -> None:
        """
        Edit the selected editor.

        Args:
            None

        Returns:
            None
        """
        current_item = self.editors_list.currentItem()
        if not current_item:
            return

        editor_name = current_item.data(Qt.ItemDataRole.UserRole)
        editors = self.settings.get_editors()
        associations = self.settings.get_editor_associations()

        dialog = EditorDialog(self)
        dialog.set_values(
            editor_name, editors.get(editor_name, ""), associations.get(editor_name, [])
        )

        if dialog.exec():
            self.settings.remove_editor(editor_name)
            name, path, extensions = dialog.get_values()
            self.settings.add_editor(name, path, extensions)
            self._refresh_editors_list()

    def _remove_editor(self) -> None:
        """
        Remove the selected editor.

        Args:
            None

        Returns:
            None
        """
        current_item = self.editors_list.currentItem()
        if not current_item:
            return

        editor_name = current_item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self,
            "Confirm Remove",
            f"Remove editor '{editor_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.settings.remove_editor(editor_name)
            self._refresh_editors_list()

    def _refresh_disabled_extensions_list(self) -> None:
        """
        Refresh the disabled extensions list.

        Args:
            None

        Returns:
            None
        """
        self.disabled_ext_list.clear()
        disabled_exts = self.settings.get_preview_disabled_extensions()
        for ext in sorted(disabled_exts):
            self.disabled_ext_list.addItem(f".{ext}")

    def _add_disabled_extension(self) -> None:
        """
        Add a file extension to the disabled list.

        Args:
            None

        Returns:
            None
        """
        from PyQt6.QtWidgets import QInputDialog

        text, ok = QInputDialog.getText(
            self,
            "Add Disabled Extension",
            "Enter file extension to disable (with or without dot):",
            QLineEdit.EchoMode.Normal,
            "",
        )

        if ok and text:
            ext = text.strip().lower().lstrip(".")
            if not ext:
                QMessageBox.warning(
                    self, "Invalid Extension", "Please enter a valid file extension."
                )
                return

            if self.settings.add_disabled_extension(ext):
                self._refresh_disabled_extensions_list()
            else:
                QMessageBox.information(
                    self, "Already Disabled", f"Extension '.{ext}' is already in the disabled list."
                )

    def _remove_disabled_extension(self) -> None:
        """
        Remove the selected extension from the disabled list.

        Args:
            None

        Returns:
            None
        """
        current_item = self.disabled_ext_list.currentItem()
        if not current_item:
            return

        ext_text = current_item.text().lstrip(".")

        if self.settings.remove_disabled_extension(ext_text):
            self._refresh_disabled_extensions_list()

    def _apply_settings(self) -> None:
        """
        Apply settings without closing the dialog.

        Args:
            None

        Returns:
            None
        """
        self._save_settings()

    def _save_settings(self) -> None:
        """
        Save all settings and apply changes to the parent window.

        Args:
            None

        Returns:
            None
        """
        self.settings.set_auto_select_editor(self.check_auto_select_editor.isChecked())
        self.settings.set_show_tray_notification(self.check_show_tray_notification.isChecked())

        startup_enabled = self.check_run_at_startup.isChecked()
        if self.settings.set_run_at_startup(startup_enabled):
            pass
        else:
            QMessageBox.warning(
                self,
                "Startup Setting",
                "Failed to update Windows startup registry. The setting has been saved but may not take effect.",
            )

        self.settings.set_show_hidden_files(self.check_show_hidden.isChecked())
        self.settings.set_show_system_files(self.check_show_system.isChecked())

        sort_settings = self.settings.get_sort_settings()
        self.settings.set_sort_settings(
            sort_settings["criteria"], sort_settings["order"], self.check_folders_first.isChecked()
        )

        self.settings.set_preview_pane_visible(self.check_show_preview.isChecked())
        self.settings.set_preview_max_size_mb(self.spin_preview_max_size.value())
        self.settings.set_preview_show_line_numbers(self.check_preview_line_numbers.isChecked())

        self.settings.set_preview_enabled_types(
            {
                "text_code": self.check_preview_text_code.isChecked(),
                "images": self.check_preview_images.isChecked(),
                "documents": self.check_preview_documents.isChecked(),
            }
        )

        if self.parent() and hasattr(self.parent(), "preview_widget"):
            self.parent().toggle_preview_pane(self.check_show_preview.isChecked())
            self.parent().preview_widget.set_max_preview_size(
                self.settings.get_preview_max_size_bytes()
            )
            self.parent().preview_widget.set_show_line_numbers(
                self.settings.get_preview_show_line_numbers()
            )
            self.parent().preview_widget.set_enabled_types(
                self.settings.get_preview_enabled_types()
            )
            self.parent().preview_widget.set_disabled_extensions(
                self.settings.get_preview_disabled_extensions()
            )

        if self.parent() and hasattr(self.parent(), "menu_bar"):
            if hasattr(self.parent().menu_bar, "show_preview_action"):
                self.parent().menu_bar.show_preview_action.setChecked(
                    self.check_show_preview.isChecked()
                )

        self.settings.save()

    def accept(self) -> None:
        """
        Save settings and close the dialog.

        Args:
            None

        Returns:
            None
        """
        self._save_settings()
        super().accept()


class EditorDialog(QDialog):
    """
    Dialog for adding or editing a custom editor.

    Attributes:
        edit_name: Line edit for the editor display name
        edit_path: Line edit for the editor executable path
        edit_extensions: Line edit for the associated extensions
    """

    def __init__(self, parent=None):
        """
        Initialize the editor dialog.

        Args:
            parent: Optional parent widget

        Returns:
            None
        """
        super().__init__(parent)
        self.setWindowTitle("Editor Settings")
        self.setMinimumWidth(500)

        self._setup_ui()

    def _setup_ui(self) -> None:
        """
        Setup the editor dialog user interface.

        Args:
            None

        Returns:
            None
        """
        layout = QVBoxLayout(self)

        form_layout = QFormLayout()

        self.edit_name = QLineEdit()
        self.edit_name.setPlaceholderText("e.g., Notepad++")
        form_layout.addRow("Name:", self.edit_name)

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
        """
        Browse for an executable file.

        Args:
            None

        Returns:
            None
        """
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Executable", "", "Executables (*.exe);;All Files (*.*)"
        )
        if path:
            self.edit_path.setText(path)

    def get_values(self) -> tuple:
        """
        Get the entered editor values.

        Args:
            None

        Returns:
            Tuple containing name, executable path, and extensions list
        """
        name = self.edit_name.text().strip()
        path = self.edit_path.text().strip()
        extensions_text = self.edit_extensions.text().strip()

        extensions = []
        if extensions_text and extensions_text != "*":
            extensions = [ext.strip() for ext in extensions_text.split(",") if ext.strip()]

        return name, path, extensions

    def set_values(self, name: str, path: str, extensions: list) -> None:
        """
        Set the dialog values.

        Args:
            name: Editor display name
            path: Executable path
            extensions: List of associated extensions

        Returns:
            None
        """
        self.edit_name.setText(name)
        self.edit_path.setText(path)
        self.edit_extensions.setText(", ".join(extensions))

    def accept(self) -> None:
        """
        Validate input and accept the dialog.

        Args:
            None

        Returns:
            None
        """
        name, path, _ = self.get_values()

        if not name:
            QMessageBox.warning(self, "Invalid Input", "Please enter an editor name.")
            return

        if not path or not Path(path).exists():
            QMessageBox.warning(self, "Invalid Input", "Please select a valid executable.")
            return

        super().accept()


class ShortcutCaptureDialog(QDialog):
    """
    Dialog for capturing keyboard shortcuts.

    Attributes:
        action_name: Friendly name of the action being edited
        current_shortcut: Current shortcut string
        captured_shortcut: Updated shortcut string
    """

    def __init__(self, action_name: str, current_shortcut: str, parent=None):
        """
        Initialize the shortcut capture dialog.

        Args:
            action_name: Friendly name of the action
            current_shortcut: Current shortcut string
            parent: Optional parent widget

        Returns:
            None
        """
        super().__init__(parent)
        self.action_name = action_name
        self.current_shortcut = current_shortcut
        self.captured_shortcut = current_shortcut

        self.setWindowTitle(f"Change Shortcut - {action_name}")
        self.setMinimumWidth(400)

        self._setup_ui()

    def _setup_ui(self) -> None:
        """
        Setup the shortcut capture dialog UI.

        Args:
            None

        Returns:
            None
        """
        layout = QVBoxLayout(self)

        instruction_label = QLabel(
            f"Press the new keyboard shortcut for '{self.action_name}'.\n"
            "Press Escape to cancel, or click Clear to remove the shortcut."
        )
        instruction_label.setWordWrap(True)
        layout.addWidget(instruction_label)

        form_layout = QFormLayout()

        self.current_label = QLabel(self.current_shortcut if self.current_shortcut else "(None)")
        form_layout.addRow("Current:", self.current_label)

        self.capture_edit = ShortcutCaptureEdit(self.current_shortcut)
        self.capture_edit.shortcut_changed.connect(self._on_shortcut_changed)
        form_layout.addRow("New:", self.capture_edit)

        layout.addLayout(form_layout)

        button_layout = QHBoxLayout()

        self.btn_clear = QPushButton("Clear")
        self.btn_clear.clicked.connect(self._clear_shortcut)
        button_layout.addWidget(self.btn_clear)

        button_layout.addStretch()

        self.btn_ok = QPushButton("OK")
        self.btn_ok.clicked.connect(self.accept)
        button_layout.addWidget(self.btn_ok)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)
        button_layout.addWidget(self.btn_cancel)

        layout.addLayout(button_layout)

    def _on_shortcut_changed(self, shortcut: str) -> None:
        """
        Handle shortcut change events.

        Args:
            shortcut: Captured shortcut string

        Returns:
            None
        """
        self.captured_shortcut = shortcut

    def _clear_shortcut(self) -> None:
        """
        Clear the shortcut.

        Args:
            None

        Returns:
            None
        """
        self.captured_shortcut = ""
        self.capture_edit.clear()

    def get_shortcut(self) -> str:
        """
        Get the captured shortcut.

        Args:
            None

        Returns:
            Captured shortcut string
        """
        return self.captured_shortcut


class ShortcutCaptureEdit(QLineEdit):
    """
    Custom line edit for capturing keyboard shortcuts.

    Attributes:
        shortcut_changed: Signal emitted when the shortcut changes
    """

    from PyQt6.QtCore import pyqtSignal

    shortcut_changed = pyqtSignal(str)

    def __init__(self, initial_shortcut: str = "", parent=None):
        """
        Initialize the shortcut capture line edit.

        Args:
            initial_shortcut: Initial shortcut string
            parent: Optional parent widget

        Returns:
            None
        """
        super().__init__(parent)
        self.setReadOnly(True)
        self.setPlaceholderText("Press keys...")
        if initial_shortcut:
            self.setText(initial_shortcut)

    def keyPressEvent(self, event) -> None:
        """
        Capture key press events and translate to a shortcut string.

        Args:
            event: Key event dispatched by Qt

        Returns:
            None
        """
        if event.key() in (Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt, Qt.Key.Key_Meta):
            return

        key = event.key()
        modifiers = event.modifiers()

        key_sequence = QKeySequence(int(key) | int(modifiers.value))
        key_text = key_sequence.toString()

        if key_text:
            self.setText(key_text)
            self.shortcut_changed.emit(key_text)

    def clear(self) -> None:
        """
        Clear the shortcut.

        Args:
            None

        Returns:
            None
        """
        super().clear()
        self.shortcut_changed.emit("")
