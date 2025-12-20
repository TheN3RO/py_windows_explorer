"""
Windows context menu integration via registry.
"""
import winreg
from pathlib import Path
from typing import Optional


class ContextMenuIntegration:
    """Manages Windows Explorer context menu integration."""
    
    APP_NAME = "PyWindowsExplorer"
    MENU_TEXT = "Open with Python Explorer"
    
    @staticmethod
    def get_executable_path() -> Path:
        """Get the path to the current executable or script."""
        import sys
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            return Path(sys.executable)
        else:
            # Running as script
            main_script = Path(__file__).parent.parent / 'main.py'
            return main_script
    
    @staticmethod
    def register_directory_context_menu(admin: bool = False) -> bool:
        """
        Register context menu for directories.
        
        Args:
            admin: If True, register for all users (requires admin rights)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            exe_path = ContextMenuIntegration.get_executable_path()
            
            # Choose registry root based on admin flag
            if admin:
                root_key = winreg.HKEY_CLASSES_ROOT
                key_path = r"Directory\shell\PyWindowsExplorer"
            else:
                root_key = winreg.HKEY_CURRENT_USER
                key_path = r"Software\Classes\Directory\shell\PyWindowsExplorer"
            
            # Create main menu entry
            with winreg.CreateKey(root_key, key_path) as key:
                winreg.SetValueEx(key, "", 0, winreg.REG_SZ, ContextMenuIntegration.MENU_TEXT)
                winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, str(exe_path))
            
            # Create command subkey
            command_path = key_path + r"\command"
            with winreg.CreateKey(root_key, command_path) as key:
                # %1 will be replaced with the selected directory path
                import sys
                if getattr(sys, 'frozen', False):
                    command = f'"{exe_path}" "%1"'
                else:
                    # Running as script - use python.exe to run the script
                    python_exe = sys.executable
                    command = f'"{python_exe}" "{exe_path}" "%1"'
                
                winreg.SetValueEx(key, "", 0, winreg.REG_SZ, command)
            
            # Also register for directory background (right-click in empty space)
            if admin:
                bg_key_path = r"Directory\Background\shell\PyWindowsExplorer"
            else:
                bg_key_path = r"Software\Classes\Directory\Background\shell\PyWindowsExplorer"
            
            with winreg.CreateKey(root_key, bg_key_path) as key:
                winreg.SetValueEx(key, "", 0, winreg.REG_SZ, ContextMenuIntegration.MENU_TEXT)
                winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, str(exe_path))
            
            bg_command_path = bg_key_path + r"\command"
            with winreg.CreateKey(root_key, bg_command_path) as key:
                if getattr(sys, 'frozen', False):
                    command = f'"{exe_path}" "%V"'
                else:
                    python_exe = sys.executable
                    command = f'"{python_exe}" "{exe_path}" "%V"'
                
                winreg.SetValueEx(key, "", 0, winreg.REG_SZ, command)
            
            return True
        except (WindowsError, OSError, PermissionError) as e:
            print(f"Failed to register context menu: {e}")
            return False
    
    @staticmethod
    def unregister_directory_context_menu(admin: bool = False) -> bool:
        """
        Remove context menu registration for directories.
        
        Args:
            admin: If True, remove from all users registry
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if admin:
                root_key = winreg.HKEY_CLASSES_ROOT
                paths = [
                    r"Directory\shell\PyWindowsExplorer",
                    r"Directory\Background\shell\PyWindowsExplorer"
                ]
            else:
                root_key = winreg.HKEY_CURRENT_USER
                paths = [
                    r"Software\Classes\Directory\shell\PyWindowsExplorer",
                    r"Software\Classes\Directory\Background\shell\PyWindowsExplorer"
                ]
            
            success = True
            for key_path in paths:
                try:
                    # Delete command subkey first
                    winreg.DeleteKey(root_key, key_path + r"\command")
                    # Then delete main key
                    winreg.DeleteKey(root_key, key_path)
                except WindowsError:
                    success = False
            
            return success
        except (WindowsError, OSError) as e:
            print(f"Failed to unregister context menu: {e}")
            return False
    
    @staticmethod
    def is_registered(admin: bool = False) -> bool:
        """
        Check if context menu is registered.
        
        Args:
            admin: If True, check all users registry
            
        Returns:
            True if registered, False otherwise
        """
        try:
            if admin:
                root_key = winreg.HKEY_CLASSES_ROOT
                key_path = r"Directory\shell\PyWindowsExplorer"
            else:
                root_key = winreg.HKEY_CURRENT_USER
                key_path = r"Software\Classes\Directory\shell\PyWindowsExplorer"
            
            winreg.OpenKey(root_key, key_path)
            return True
        except WindowsError:
            return False
    
    @staticmethod
    def register_drive_context_menu(admin: bool = False) -> bool:
        """
        Register context menu for drives.
        
        Args:
            admin: If True, register for all users
            
        Returns:
            True if successful
        """
        try:
            exe_path = ContextMenuIntegration.get_executable_path()
            
            if admin:
                root_key = winreg.HKEY_CLASSES_ROOT
                key_path = r"Drive\shell\PyWindowsExplorer"
            else:
                root_key = winreg.HKEY_CURRENT_USER
                key_path = r"Software\Classes\Drive\shell\PyWindowsExplorer"
            
            with winreg.CreateKey(root_key, key_path) as key:
                winreg.SetValueEx(key, "", 0, winreg.REG_SZ, ContextMenuIntegration.MENU_TEXT)
                winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, str(exe_path))
            
            command_path = key_path + r"\command"
            with winreg.CreateKey(root_key, command_path) as key:
                import sys
                if getattr(sys, 'frozen', False):
                    command = f'"{exe_path}" "%1"'
                else:
                    python_exe = sys.executable
                    command = f'"{python_exe}" "{exe_path}" "%1"'
                
                winreg.SetValueEx(key, "", 0, winreg.REG_SZ, command)
            
            return True
        except (WindowsError, OSError, PermissionError):
            return False
