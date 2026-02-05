"""Toolbar view for navigation and search functionality."""

from pathlib import Path

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QSize, Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QAction, QIcon, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMenu,
    QPushButton,
    QToolBar,
    QWidget,
)

from src.core.sorter import GroupCriteria, SortCriteria, SortOrder
from src.utils import get_asset_path


class ToolbarView(QToolBar):
    """
    Custom toolbar with navigation and search functionality.

    Attributes:
        parent_window: Parent main window instance
        btn_back: Back navigation button
        btn_forward: Forward navigation button
        hideout_panel: Panel for selection-based actions
        hideout_panel_animation: Animation for the hideout panel
        btn_cut: Cut action button
        btn_copy: Copy action button
        btn_paste: Paste action button
        btn_delete: Delete action button
        btn_rename: Rename action button
        actions_panel: Panel for always-visible actions
        btn_add_new: Add new item button
        btn_refresh: Refresh button
        search_toggle_btn: Toggle button for search panel
        search_panel: Search/filter panel
        search_panel_animation: Animation for search panel
        search_bar: Search input
        sort_combo: Sort criteria selector
        group_combo: Group criteria selector
    """

    back_clicked = pyqtSignal()
    forward_clicked = pyqtSignal()

    def __init__(self, parent=None):
        """
        Initialize the toolbar and build its UI.

        Args:
            parent: Parent widget
        """
        super().__init__("Navigation Toolbar", parent)
        self.parent_window = parent
        self.setMovable(False)
        self.setIconSize(QSize(16, 16))
        self.setFixedHeight(40)

        self.btn_back = None
        self.btn_forward = None
        self.hideout_panel = None
        self.hideout_panel_animation = None
        self.btn_cut = None
        self.btn_copy = None
        self.btn_paste = None
        self.btn_delete = None
        self.btn_rename = None
        self.actions_panel = None
        self.btn_add_new = None
        self.btn_refresh = None
        self.search_toggle_btn = None
        self.search_panel = None
        self.search_panel_animation = None
        self.search_bar = None
        self.sort_combo = None
        self.group_combo = None
        
        # Store shortcuts for cleanup/refresh
        self._shortcuts = []

        self._setup_toolbar()

    def _setup_toolbar(self) -> None:
        """
        Setup toolbar widgets.
        """
        self.btn_back = QPushButton()
        back_icon_path = get_asset_path("icon/arrow-small-left.png")
        self.btn_back.setIcon(QIcon(str(back_icon_path)))
        self.btn_back.setIconSize(QSize(16, 16))
        self.btn_back.setFixedSize(QSize(26, 26))
        back_shortcut = self.parent_window.settings.get_shortcut('back') if self.parent_window else 'Alt+Left'
        self.btn_back.setToolTip(f"Go back ({back_shortcut})")
        self.btn_back.setEnabled(False)
        self.btn_back.setFlat(True)
        self.btn_back.clicked.connect(self._on_back_clicked)
        self.addWidget(self.btn_back)

        self.btn_forward = QPushButton()
        forward_icon_path = get_asset_path("icon/arrow-small-right.png")
        self.btn_forward.setIcon(QIcon(str(forward_icon_path)))
        self.btn_forward.setIconSize(QSize(16, 16))
        self.btn_forward.setFixedSize(QSize(26, 26))
        forward_shortcut = self.parent_window.settings.get_shortcut('forward') if self.parent_window else 'Alt+Right'
        self.btn_forward.setToolTip(f"Go forward ({forward_shortcut})")
        self.btn_forward.setEnabled(False)
        self.btn_forward.setFlat(True)
        self.btn_forward.clicked.connect(self._on_forward_clicked)
        self.addWidget(self.btn_forward)

        separator = QLabel()
        separator.setObjectName("toolbar-separator")
        self.addWidget(separator)

        self._create_hideout_actions_panel()
        self.addWidget(self.hideout_panel)

        self._create_actions_panel()
        self.addWidget(self.actions_panel)

        separator = QLabel()
        separator.setObjectName("toolbar-separator")
        self.addWidget(separator)

        self.search_toggle_btn = QPushButton()
        filter_icon_path = get_asset_path("icon/filter.png")
        self.search_toggle_btn.setIcon(QIcon(str(filter_icon_path)))
        self.search_toggle_btn.setIconSize(QSize(14, 14))
        self.search_toggle_btn.setFixedSize(QSize(24, 24))
        self.search_toggle_btn.setFlat(True)
        search_shortcut = self.parent_window.settings.get_shortcut('search') if self.parent_window else 'Ctrl+F'
        self.search_toggle_btn.setToolTip(f"Show Search/Filter Options ({search_shortcut})")
        self.search_toggle_btn.setCheckable(True)
        self.search_toggle_btn.toggled.connect(self.toggle_search_panel)
        self.addWidget(self.search_toggle_btn)

        self._create_search_panel()
        self.addWidget(self.search_panel)

        self._setup_shortcuts()

    def _create_hideout_actions_panel(self) -> None:
        """
        Create the hideout actions panel for selection-based actions.
        """
        self.hideout_panel = QWidget()
        hideout_layout = QHBoxLayout(self.hideout_panel)
        hideout_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_cut = QPushButton()
        cut_icon_path = get_asset_path("icon/cut.png")
        self.btn_cut.setIcon(QIcon(str(cut_icon_path)))
        self.btn_cut.setIconSize(QSize(14, 14))
        self.btn_cut.setFixedSize(QSize(24, 24))
        self.btn_cut.setFlat(True)
        cut_shortcut = self.parent_window.settings.get_shortcut('cut') if self.parent_window else 'Ctrl+X'
        self.btn_cut.setToolTip(f"Cut ({cut_shortcut})")
        self.btn_cut.clicked.connect(self._on_cut_clicked)
        hideout_layout.addWidget(self.btn_cut)

        self.btn_copy = QPushButton()
        copy_icon_path = get_asset_path("icon/copy.png")
        self.btn_copy.setIcon(QIcon(str(copy_icon_path)))
        self.btn_copy.setIconSize(QSize(14, 14))
        self.btn_copy.setFixedSize(QSize(24, 24))
        self.btn_copy.setFlat(True)
        copy_shortcut = self.parent_window.settings.get_shortcut('copy') if self.parent_window else 'Ctrl+C'
        self.btn_copy.setToolTip(f"Copy ({copy_shortcut})")
        self.btn_copy.clicked.connect(self._on_copy_clicked)
        hideout_layout.addWidget(self.btn_copy)

        self.btn_paste = QPushButton()
        paste_icon_path = get_asset_path("icon/paste.png")
        self.btn_paste.setIcon(QIcon(str(paste_icon_path)))
        self.btn_paste.setIconSize(QSize(14, 14))
        self.btn_paste.setFixedSize(QSize(24, 24))
        self.btn_paste.setFlat(True)
        paste_shortcut = self.parent_window.settings.get_shortcut('paste') if self.parent_window else 'Ctrl+V'
        self.btn_paste.setToolTip(f"Paste ({paste_shortcut})")
        self.btn_paste.clicked.connect(self._on_paste_clicked)
        hideout_layout.addWidget(self.btn_paste)

        self.btn_delete = QPushButton()
        delete_icon_path = get_asset_path("icon/delete.png")
        self.btn_delete.setIcon(QIcon(str(delete_icon_path)))
        self.btn_delete.setIconSize(QSize(14, 14))
        self.btn_delete.setFixedSize(QSize(24, 24))
        self.btn_delete.setFlat(True)
        delete_shortcut = self.parent_window.settings.get_shortcut('delete') if self.parent_window else 'Delete'
        self.btn_delete.setToolTip(f"Delete ({delete_shortcut})")
        self.btn_delete.clicked.connect(self._on_delete_clicked)
        hideout_layout.addWidget(self.btn_delete)

        self.btn_rename = QPushButton()
        rename_icon_path = get_asset_path("icon/rename.png")
        self.btn_rename.setIcon(QIcon(str(rename_icon_path)))
        self.btn_rename.setIconSize(QSize(14, 14))
        self.btn_rename.setFixedSize(QSize(24, 24))
        self.btn_rename.setFlat(True)
        rename_shortcut = self.parent_window.settings.get_shortcut('rename') if self.parent_window else 'F2'
        self.btn_rename.setToolTip(f"Rename ({rename_shortcut})")
        self.btn_rename.clicked.connect(self._on_rename_clicked)
        hideout_layout.addWidget(self.btn_rename)

        separator = QLabel()
        separator.setObjectName("toolbar-separator")
        hideout_layout.addWidget(separator)

        self.hideout_panel.setMaximumWidth(0)
        self.hideout_panel_animation = QPropertyAnimation(self.hideout_panel, b"maximumWidth")
        self.hideout_panel_animation.setDuration(150)
        self.hideout_panel_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)

    def _create_actions_panel(self) -> None:
        """
        Create the always-visible actions panel.
        """
        self.actions_panel = QWidget()
        actions_layout = QHBoxLayout(self.actions_panel)
        actions_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_add_new = QPushButton()
        add_icon_path = get_asset_path("icon/folder-plus-circle.png")
        self.btn_add_new.setIcon(QIcon(str(add_icon_path)))
        self.btn_add_new.setIconSize(QSize(14, 14))
        self.btn_add_new.setFixedSize(QSize(24, 24))
        self.btn_add_new.setFlat(True)
        new_shortcut = self.parent_window.settings.get_shortcut('new') if self.parent_window else 'Ctrl+N'
        self.btn_add_new.setToolTip(f"Add New Item ({new_shortcut})")
        self.btn_add_new.clicked.connect(self._on_create_new_clicked)
        actions_layout.addWidget(self.btn_add_new)

        self.btn_refresh = QPushButton()
        refresh_icon_path = get_asset_path("icon/refresh.png")
        self.btn_refresh.setIcon(QIcon(str(refresh_icon_path)))
        self.btn_refresh.setIconSize(QSize(14, 14))
        self.btn_refresh.setFixedSize(QSize(24, 24))
        self.btn_refresh.setFlat(True)
        refresh_shortcut = self.parent_window.settings.get_shortcut('refresh') if self.parent_window else 'F5'
        self.btn_refresh.setToolTip(f"Refresh ({refresh_shortcut})")
        self.btn_refresh.clicked.connect(self._on_refresh_clicked)
        actions_layout.addWidget(self.btn_refresh)

    def _create_search_panel(self) -> None:
        """
        Create the search and filter panel.
        """
        self.search_panel = QWidget()
        self.search_panel.setMaximumWidth(0)
        search_layout = QHBoxLayout(self.search_panel)
        search_layout.setContentsMargins(5, 5, 5, 5)

        search_layout.addWidget(QLabel("Search:"))
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Filter by name...")
        self.search_bar.textChanged.connect(self.on_search_changed)
        search_layout.addWidget(self.search_bar)

        search_layout.addWidget(QLabel("Sort:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(
            ["Name", "Size", "Modified Date", "Created Date", "Extension", "Type"]
        )
        self.sort_combo.currentIndexChanged.connect(self.on_sort_changed)
        search_layout.addWidget(self.sort_combo)

        search_layout.addWidget(QLabel("Group:"))
        self.group_combo = QComboBox()
        self.group_combo.addItems(["None", "Type", "Extension", "Modified Date", "Size"])
        self.group_combo.currentIndexChanged.connect(self.on_group_changed)
        search_layout.addWidget(self.group_combo)

        self.search_panel_animation = QPropertyAnimation(self.search_panel, b"maximumWidth")
        self.search_panel_animation.setDuration(200)
        self.search_panel_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)

    def _setup_shortcuts(self) -> None:
        """
        Setup keyboard shortcuts for toolbar actions.
        """
        if not self.parent_window:
            return

        # Clear existing shortcuts
        for shortcut in self._shortcuts:
            shortcut.setEnabled(False)
            shortcut.deleteLater()
        self._shortcuts.clear()

        settings = self.parent_window.settings

        cut_shortcut = QShortcut(QKeySequence(settings.get_shortcut('cut')), self.parent_window)
        cut_shortcut.activated.connect(self._on_cut_clicked)
        self._shortcuts.append(cut_shortcut)

        copy_shortcut = QShortcut(QKeySequence(settings.get_shortcut('copy')), self.parent_window)
        copy_shortcut.activated.connect(self._on_copy_clicked)
        self._shortcuts.append(copy_shortcut)

        paste_shortcut = QShortcut(QKeySequence(settings.get_shortcut('paste')), self.parent_window)
        paste_shortcut.activated.connect(self._on_paste_clicked)
        self._shortcuts.append(paste_shortcut)

        delete_shortcut = QShortcut(QKeySequence(settings.get_shortcut('delete')), self.parent_window)
        delete_shortcut.activated.connect(self._on_delete_clicked)
        self._shortcuts.append(delete_shortcut)

        rename_shortcut = QShortcut(QKeySequence(settings.get_shortcut('rename')), self.parent_window)
        rename_shortcut.activated.connect(self._on_rename_clicked)
        self._shortcuts.append(rename_shortcut)

        refresh_shortcut = QShortcut(QKeySequence(settings.get_shortcut('refresh')), self.parent_window)
        refresh_shortcut.activated.connect(self._on_refresh_clicked)
        self._shortcuts.append(refresh_shortcut)

        new_shortcut = QShortcut(QKeySequence(settings.get_shortcut('new')), self.parent_window)
        new_shortcut.activated.connect(self._on_create_new_clicked)
        self._shortcuts.append(new_shortcut)

        search_shortcut = QShortcut(QKeySequence(settings.get_shortcut('search')), self.parent_window)
        search_shortcut.activated.connect(self._on_search_shortcut_activated)
        self._shortcuts.append(search_shortcut)

    def refresh_shortcuts(self) -> None:
        """
        Refresh all shortcuts with updated settings.
        
        Called when shortcuts are changed in settings to update bindings immediately.
        """
        self._setup_shortcuts()
        self._update_tooltips()

    def _update_tooltips(self) -> None:
        """
        Update button tooltips to reflect current shortcut bindings.
        """
        if not self.parent_window:
            return

        settings = self.parent_window.settings

        back_shortcut = settings.get_shortcut('back') if self.parent_window else 'Alt+Left'
        self.btn_back.setToolTip(f"Go back ({back_shortcut})")

        forward_shortcut = settings.get_shortcut('forward') if self.parent_window else 'Alt+Right'
        self.btn_forward.setToolTip(f"Go forward ({forward_shortcut})")

        cut_shortcut = settings.get_shortcut('cut') if self.parent_window else 'Ctrl+X'
        self.btn_cut.setToolTip(f"Cut ({cut_shortcut})")

        copy_shortcut = settings.get_shortcut('copy') if self.parent_window else 'Ctrl+C'
        self.btn_copy.setToolTip(f"Copy ({copy_shortcut})")

        paste_shortcut = settings.get_shortcut('paste') if self.parent_window else 'Ctrl+V'
        self.btn_paste.setToolTip(f"Paste ({paste_shortcut})")

        delete_shortcut = settings.get_shortcut('delete') if self.parent_window else 'Delete'
        self.btn_delete.setToolTip(f"Delete ({delete_shortcut})")

        rename_shortcut = settings.get_shortcut('rename') if self.parent_window else 'F2'
        self.btn_rename.setToolTip(f"Rename ({rename_shortcut})")

        new_shortcut = settings.get_shortcut('new') if self.parent_window else 'Ctrl+N'
        self.btn_add_new.setToolTip(f"Add New Item ({new_shortcut})")

        refresh_shortcut = settings.get_shortcut('refresh') if self.parent_window else 'F5'
        self.btn_refresh.setToolTip(f"Refresh ({refresh_shortcut})")

        search_shortcut = settings.get_shortcut('search') if self.parent_window else 'Ctrl+F'
        self.search_toggle_btn.setToolTip(f"Show Search/Filter Options ({search_shortcut})")

    def _on_search_shortcut_activated(self) -> None:
        """
        Handle search shortcut activation to toggle panel and focus search input.
        
        Toggles the panel visibility. If opening, focuses the search bar after animation.
        """
        # Toggle the search panel visibility
        is_opening = not self.search_toggle_btn.isChecked()
        self.search_toggle_btn.setChecked(is_opening)
        
        # If panel is opening, focus the search bar after animation completes
        if is_opening:
            # Wait slightly longer than animation duration (200ms) before focusing
            QTimer.singleShot(210, self._focus_search_bar)

    def _focus_search_bar(self) -> None:
        """
        Focus and select all text in the search bar.
        """
        if self.search_panel.maximumWidth() > 0:
            self.search_bar.setFocus()
            self.search_bar.selectAll()

    def toggle_search_panel(self, checked: bool) -> None:
        """
        Toggle the visibility of the search panel with animation.

        Args:
            checked: True to show the search panel, False to hide
        """
        if checked:
            available_width = self._calculate_available_width()
            target_width = min(600, available_width)

            self.search_panel_animation.setStartValue(0)
            self.search_panel_animation.setEndValue(target_width)
            self.search_panel_animation.start()
        else:
            current_width = self.search_panel.maximumWidth()
            self.search_panel_animation.setStartValue(current_width)
            self.search_panel_animation.setEndValue(0)
            self.search_panel_animation.start()

    def _calculate_available_width(self) -> int:
        """
        Calculate available width for the search panel.

        Returns:
            Available width in pixels
        """
        if not self.parent_window:
            return 600

        toolbar_width = self.width()

        used_width = 0
        used_width += 26 * 2
        used_width += 10
        used_width += 140 if self.hideout_panel.maximumWidth() > 0 else 0
        used_width += 60
        used_width += 24
        used_width += 40

        available_width = toolbar_width - used_width
        return max(300, available_width)

    def _on_back_clicked(self) -> None:
        """
        Handle back button click.
        """
        if self.parent_window and hasattr(self.parent_window, "navigation_handler"):
            self.parent_window.navigation_handler.go_back()
        self.back_clicked.emit()

    def _on_forward_clicked(self) -> None:
        """
        Handle forward button click.
        """
        if self.parent_window and hasattr(self.parent_window, "navigation_handler"):
            self.parent_window.navigation_handler.go_forward()
        self.forward_clicked.emit()

    def on_search_changed(self, text: str) -> None:
        """
        Handle search text changes.

        Args:
            text: Search text
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        file_list = self.parent_window.pane_manager.get_active_file_list()
        file_list.filter_by_name(text)

    def on_sort_changed(self, index: int) -> None:
        """
        Handle sort criteria changes.

        Args:
            index: Selected index in the sort combo
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        criteria_map = {
            0: SortCriteria.NAME,
            1: SortCriteria.SIZE,
            2: SortCriteria.MODIFIED_DATE,
            3: SortCriteria.CREATED_DATE,
            4: SortCriteria.EXTENSION,
            5: SortCriteria.TYPE,
        }
        criteria = criteria_map.get(index, SortCriteria.NAME)
        file_list = self.parent_window.pane_manager.get_active_file_list()
        file_list.sort_by_criteria(criteria, SortOrder.ASCENDING)

    def on_group_changed(self, index: int) -> None:
        """
        Handle group criteria changes.

        Args:
            index: Selected index in the group combo
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        criteria_map = {
            0: GroupCriteria.NONE,
            1: GroupCriteria.TYPE,
            2: GroupCriteria.EXTENSION,
            3: GroupCriteria.MODIFIED_DATE,
            4: GroupCriteria.SIZE,
        }
        criteria = criteria_map.get(index, GroupCriteria.NONE)
        file_list = self.parent_window.pane_manager.get_active_file_list()
        file_list.group_by_criteria(criteria)

    def update_actions_visibility(self, has_selection: bool) -> None:
        """
        Show or hide action buttons based on selection and clipboard state.

        Args:
            has_selection: True if the file list has a selection
        """
        has_clipboard = False
        if self.parent_window and hasattr(self.parent_window, "shell_ops"):
            has_clipboard = self.parent_window.shell_ops.check_clipboard_has_files()

        should_show = has_selection or has_clipboard

        if should_show:
            if self.hideout_panel.maximumWidth() == 0:
                self.hideout_panel_animation.setStartValue(0)
                self.hideout_panel_animation.setEndValue(140)
                self.hideout_panel_animation.start()
        else:
            if self.hideout_panel.maximumWidth() > 0:
                self.hideout_panel_animation.setStartValue(140)
                self.hideout_panel_animation.setEndValue(0)
                self.hideout_panel_animation.start()

    def _on_cut_clicked(self) -> None:
        """
        Handle cut button click.
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        file_list = self.parent_window.pane_manager.get_active_file_list()
        selected_items = file_list.get_selected_paths()

        if selected_items and hasattr(self.parent_window, "shell_ops"):
            self.parent_window.shell_ops.cut_to_clipboard(selected_items)
            self.parent_window.status_bar.showMessage(f"Cut {len(selected_items)} item(s)")
            self.update_actions_visibility(len(selected_items) > 0)

    def _on_copy_clicked(self) -> None:
        """
        Handle copy button click.
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        file_list = self.parent_window.pane_manager.get_active_file_list()
        selected_items = file_list.get_selected_paths()

        if selected_items and hasattr(self.parent_window, "shell_ops"):
            self.parent_window.shell_ops.copy_to_clipboard(selected_items)
            self.parent_window.status_bar.showMessage(f"Copied {len(selected_items)} item(s)")
            self.update_actions_visibility(len(selected_items) > 0)

    def _on_paste_clicked(self) -> None:
        """
        Handle paste button click.
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        pane = self.parent_window.pane_manager.active_pane
        current_path = self.parent_window.pane_manager.get_current_path(pane)

        if hasattr(self.parent_window, "shell_ops"):
            success = self.parent_window.shell_ops.paste_from_clipboard(current_path)
            if success:
                self.parent_window.status_bar.showMessage("Pasted successfully")
                self.parent_window.pane_manager.refresh_all()
            else:
                self.parent_window.status_bar.showMessage("Paste failed or clipboard is empty")

    def _on_delete_clicked(self) -> None:
        """
        Handle delete button click.
        """
        if not self.parent_window or not hasattr(self.parent_window, "context_menu_handler"):
            return

        file_list = self.parent_window.pane_manager.get_active_file_list()
        selected_items = file_list.get_selected_paths()

        if selected_items:
            for item in selected_items:
                self.parent_window.context_menu_handler.delete_item(item)

    def _on_rename_clicked(self) -> None:
        """
        Handle rename button click.
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        file_list = self.parent_window.pane_manager.get_active_file_list()
        selected_items = file_list.get_selected_paths()

        if len(selected_items) == 1:
            file_list.start_rename_mode()
        elif len(selected_items) == 0:
            self.parent_window.status_bar.showMessage("No file selected")
        else:
            self.parent_window.status_bar.showMessage("Can only rename one file at a time")

    def _on_create_new_clicked(self) -> None:
        """
        Handle create new item button click.
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        menu = QMenu(self.parent_window)

        new_folder_action = QAction("New Folder", self.parent_window)
        new_folder_action.triggered.connect(self._create_new_folder)
        menu.addAction(new_folder_action)

        new_file_action = QAction("New File", self.parent_window)
        new_file_action.triggered.connect(self._create_new_file)
        menu.addAction(new_file_action)

        menu.exec(self.btn_add_new.mapToGlobal(self.btn_add_new.rect().bottomLeft()))

    def _create_new_folder(self) -> None:
        """
        Create a new folder in the current directory.
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        pane = self.parent_window.pane_manager.active_pane
        current_path = self.parent_window.pane_manager.get_current_path(pane)

        folder_name, ok = QInputDialog.getText(
            self.parent_window,
            "New Folder",
            "Enter folder name:",
            QLineEdit.EchoMode.Normal,
            "New Folder",
        )

        if ok and folder_name:
            try:
                new_folder_path = current_path / folder_name
                new_folder_path.mkdir(parents=True, exist_ok=False)
                self.parent_window.status_bar.showMessage(f"Created folder: {folder_name}")
                file_list = self.parent_window.pane_manager.get_active_file_list()
                file_list.refresh(restore_selection=False)
                self._select_item_by_path(file_list, new_folder_path)
            except FileExistsError:
                self.parent_window.status_bar.showMessage(f"Folder '{folder_name}' already exists")
            except Exception as e:
                self.parent_window.status_bar.showMessage(f"Failed to create folder: {str(e)}")

    def _create_new_file(self) -> None:
        """
        Create a new file in the current directory.
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return

        pane = self.parent_window.pane_manager.active_pane
        current_path = self.parent_window.pane_manager.get_current_path(pane)

        file_name, ok = QInputDialog.getText(
            self.parent_window,
            "New File",
            "Enter file name:",
            QLineEdit.EchoMode.Normal,
            "new_file.txt",
        )

        if ok and file_name:
            try:
                new_file_path = current_path / file_name
                new_file_path.touch(exist_ok=False)
                self.parent_window.status_bar.showMessage(f"Created file: {file_name}")
                file_list = self.parent_window.pane_manager.get_active_file_list()
                file_list.refresh(restore_selection=False)
                self._select_item_by_path(file_list, new_file_path)
            except FileExistsError:
                self.parent_window.status_bar.showMessage(f"File '{file_name}' already exists")
            except Exception as e:
                self.parent_window.status_bar.showMessage(f"Failed to create file: {str(e)}")

    def _on_refresh_clicked(self) -> None:
        """
        Handle refresh button click.
        """
        if not self.parent_window or not hasattr(self.parent_window, "pane_manager"):
            return
        self.parent_window.pane_manager.refresh_active_pane()

    def _select_item_by_path(self, file_list, item_path: Path) -> None:
        """
        Select an item in the file list by its path.

        Args:
            file_list: File list view instance
            item_path: Path of the item to select
        """
        target_path_str = str(item_path)

        for i in range(file_list.topLevelItemCount()):
            item = file_list.topLevelItem(i)
            path_str = item.data(0, Qt.ItemDataRole.UserRole)
            if path_str == target_path_str:
                file_list.clearSelection()
                item.setSelected(True)
                file_list.setCurrentItem(item)
                file_list.scrollToItem(item)
                break
