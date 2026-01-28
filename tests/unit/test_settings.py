"""
Unit tests for Settings class.
"""
import pytest
from src.config.settings import Settings


class TestSettings:
    """
    Test Settings class functionality.

    Attributes:
        None
    """

    def test_initialization(self, settings_instance):
        """
        Test Settings initialization with defaults.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        assert s.get("auto_select_editor") is True
        assert s.get("show_hidden_files") is False
        assert s.get("show_system_files") is False

    def test_save_and_load(self, settings_instance):
        """
        Test saving and loading settings.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        s.set("test_key", "test_value")
        assert s.save()
        
        s2 = Settings(config_path=s.config_path)
        assert s2.get("test_key") == "test_value"

    def test_add_editor(self, settings_instance):
        """
        Test adding a custom editor.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        s.add_editor("TestEditor", "C:\\test.exe", [".txt", ".py"])
        
        editors = s.get_editors()
        assert "TestEditor" in editors
        assert editors["TestEditor"] == "C:\\test.exe"
        
        associations = s.get_editor_associations()
        assert "TestEditor" in associations
        assert ".txt" in associations["TestEditor"]

    def test_remove_editor(self, settings_instance):
        """
        Test removing an editor.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        s.add_editor("TestEditor", "C:\\test.exe")
        assert s.remove_editor("TestEditor")
        assert "TestEditor" not in s.get_editors()

    def test_remove_nonexistent_editor(self, settings_instance):
        """
        Test removing a nonexistent editor.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        assert not s.remove_editor("NonexistentEditor")

    def test_update_editor_extensions(self, settings_instance):
        """
        Test updating editor file extensions.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        s.add_editor("TestEditor", "C:\\test.exe", [".txt"])
        
        result = s.update_editor_extensions("TestEditor", [".txt", ".py", ".js"])
        assert result
        
        associations = s.get_editor_associations()
        assert len(associations["TestEditor"]) == 3

    def test_preview_settings(self, settings_instance):
        """
        Test preview pane settings.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        
        s.set_preview_pane_visible(False)
        assert not s.get_preview_pane_visible()
        
        s.set_preview_max_size_mb(5.0)
        assert s.get_preview_max_size_mb() == 5.0
        assert s.get_preview_max_size_bytes() == 5.0 * 1024 * 1024

    def test_preview_line_numbers(self, settings_instance):
        """
        Test preview line numbers setting.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        assert s.get_preview_show_line_numbers()
        
        s.set_preview_show_line_numbers(False)
        assert not s.get_preview_show_line_numbers()

    def test_preview_enabled_types(self, settings_instance):
        """
        Test preview enabled types.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        
        enabled = s.get_preview_enabled_types()
        assert enabled["text_code"]
        assert enabled["images"]
        assert enabled["documents"]
        
        s.set_preview_type_enabled("images", False)
        assert not s.is_preview_type_enabled("images")

    def test_preview_disabled_extensions(self, settings_instance):
        """
        Test preview disabled extensions.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        
        assert s.add_disabled_extension("exe")
        assert s.is_extension_disabled("exe")
        
        assert not s.add_disabled_extension("exe")
        
        assert s.remove_disabled_extension("exe")
        assert not s.is_extension_disabled("exe")

    def test_shortcuts(self, settings_instance):
        """
        Test keyboard shortcut management.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        shortcut = s.get_shortcut("cut")
        assert shortcut == "Ctrl+X"
        
        s.set_shortcut("cut", "Ctrl+Shift+X")
        assert s.get_shortcut("cut") == "Ctrl+Shift+X"

    def test_reset_shortcuts(self, settings_instance):
        """
        Test resetting shortcuts to defaults.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        s.set_shortcut("cut", "Ctrl+Shift+X")
        s.reset_shortcuts()
        assert s.get_shortcut("cut") == "Ctrl+X"

    def test_recent_folders(self, settings_instance):
        """
        Test recent folders management.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        s.add_recent_folder("C:\\folder1")
        s.add_recent_folder("C:\\folder2")
        
        recent = s.get_recent_folders()
        assert "C:\\folder1" in recent
        assert "C:\\folder2" in recent
        
        s.clear_recent_folders()
        assert len(s.get_recent_folders()) == 0

    def test_favorite_folders(self, settings_instance):
        """
        Test favorite folders management.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        assert s.add_favorite_folder("C:\\favorite1")
        assert not s.add_favorite_folder("C:\\favorite1")
        
        assert s.is_favorite("C:\\favorite1")
        assert not s.is_favorite("C:\\favorite2")
        
        assert s.remove_favorite_folder("C:\\favorite1")
        assert not s.remove_favorite_folder("C:\\favorite1")

    def test_sort_settings(self, settings_instance):
        """
        Test sort settings management.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        s.set_sort_settings("size", "desc", False)
        
        sort_settings = s.get_sort_settings()
        assert sort_settings["criteria"] == "size"
        assert sort_settings["order"] == "desc"
        assert not sort_settings["folders_first"]

    def test_group_criteria(self, settings_instance):
        """
        Test group criteria setting.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        assert s.get_group_criteria() == "none"
        
        s.set_group_criteria("extension")
        assert s.get_group_criteria() == "extension"

    def test_window_geometry(self, settings_instance):
        """
        Test window geometry settings.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        s.set_window_geometry(1920, 1080, 50, 100)
        
        geometry = s.get_window_geometry()
        assert geometry["width"] == 1920
        assert geometry["height"] == 1080
        assert geometry["x"] == 50
        assert geometry["y"] == 100

    def test_last_path(self, settings_instance):
        """
        Test last path storage.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        s.set_last_path("C:\\test\\left", "left")
        s.set_last_path("C:\\test\\right", "right")
        
        assert s.get_last_path("left") == "C:\\test\\left"
        assert s.get_last_path("right") == "C:\\test\\right"

    def test_show_hidden_files(self, settings_instance):
        """
        Test show hidden files setting.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        assert not s.get_show_hidden_files()
        
        s.set_show_hidden_files(True)
        assert s.get_show_hidden_files()

    def test_show_system_files(self, settings_instance):
        """
        Test show system files setting.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        assert not s.get_show_system_files()
        
        s.set_show_system_files(True)
        assert s.get_show_system_files()

    def test_auto_select_editor(self, settings_instance):
        """
        Test auto select editor setting.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        assert s.get_auto_select_editor()
        
        s.set_auto_select_editor(False)
        assert not s.get_auto_select_editor()

    def test_show_tray_notification(self, settings_instance):
        """
        Test show tray notification setting.

        Args:
            settings_instance: Settings fixture

        Returns:
            None
        """
        s = settings_instance
        assert s.get_show_tray_notification()
        
        s.set_show_tray_notification(False)
        assert not s.get_show_tray_notification()
