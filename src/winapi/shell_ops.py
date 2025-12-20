"""
Windows shell operations using pywin32.
"""
import os
from pathlib import Path
from typing import Optional, Tuple
import win32api
import win32con
import win32gui
import pywintypes
from send2trash import send2trash as _send2trash


class ShellOperations:
    """Windows shell operations wrapper."""
    
    @staticmethod
    def get_file_icon(file_path: Path, large: bool = False) -> Optional[int]:
        """
        Get the system icon for a file or directory.
        
        Args:
            file_path: Path to file or directory
            large: If True, get large icon; otherwise small icon
            
        Returns:
            Icon handle or None if failed
        """
        try:
            import win32ui
            from win32com.shell import shell, shellcon
            
            flags = shellcon.SHGFI_ICON
            if large:
                flags |= shellcon.SHGFI_LARGEICON
            else:
                flags |= shellcon.SHGFI_SMALLICON
            
            ret, info = shell.SHGetFileInfo(
                str(file_path),
                0,
                flags
            )
            
            if ret:
                return info[0]  # hIcon
            return None
        except (ImportError, Exception):
            return None
    
    @staticmethod
    def get_file_type_name(file_path: Path) -> str:
        """
        Get the Windows file type description.
        
        Args:
            file_path: Path to file or directory
            
        Returns:
            File type description (e.g., "Text Document")
        """
        try:
            from win32com.shell import shell, shellcon
            
            ret, info = shell.SHGetFileInfo(
                str(file_path),
                0,
                shellcon.SHGFI_TYPENAME
            )
            
            if ret and len(info) > 2:
                return info[2]  # szTypeName
            return ""
        except (ImportError, Exception):
            return ""
    
    @staticmethod
    def open_properties_dialog(file_path: Path) -> bool:
        """
        Open Windows properties dialog for a file or directory.
        
        Args:
            file_path: Path to file or directory
            
        Returns:
            True if successful
        """
        try:
            from win32com.shell import shell, shellcon
            
            shell.ShellExecuteEx(
                fMask=shellcon.SEE_MASK_INVOKEIDLIST,
                lpVerb='properties',
                lpFile=str(file_path),
                nShow=win32con.SW_SHOW
            )
            return True
        except Exception:
            return False
    
    @staticmethod
    def send_to_recycle_bin(path: Path) -> bool:
        """
        Move file or directory to Recycle Bin.
        
        Args:
            path: Path to file or directory
            
        Returns:
            True if successful
        """
        try:
            _send2trash(str(path))
            return True
        except Exception:
            return False
    
    @staticmethod
    def copy_to_clipboard(text: str) -> bool:
        """
        Copy text to Windows clipboard.
        
        Args:
            text: Text to copy
            
        Returns:
            True if successful
        """
        try:
            import win32clipboard
            
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardText(text, win32con.CF_UNICODETEXT)
            win32clipboard.CloseClipboard()
            return True
        except Exception:
            return False
    
    @staticmethod
    def get_clipboard_text() -> Optional[str]:
        """
        Get text from Windows clipboard.
        
        Returns:
            Clipboard text or None
        """
        try:
            import win32clipboard
            
            win32clipboard.OpenClipboard()
            try:
                text = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
                return text
            finally:
                win32clipboard.CloseClipboard()
        except Exception:
            return None
    
    @staticmethod
    def create_shortcut(
        target_path: Path,
        shortcut_path: Path,
        description: str = "",
        working_dir: Optional[Path] = None
    ) -> bool:
        """
        Create a Windows shortcut (.lnk file).
        
        Args:
            target_path: Path to target file/directory
            shortcut_path: Path for the shortcut file
            description: Shortcut description
            working_dir: Working directory for the shortcut
            
        Returns:
            True if successful
        """
        try:
            import win32com.client
            
            shell = win32com.client.Dispatch("WScript.Shell")
            shortcut = shell.CreateShortCut(str(shortcut_path))
            shortcut.Targetpath = str(target_path)
            shortcut.Description = description
            if working_dir:
                shortcut.WorkingDirectory = str(working_dir)
            shortcut.save()
            return True
        except Exception:
            return False
    
    @staticmethod
    def get_drive_info(drive_letter: str) -> Optional[dict]:
        """
        Get information about a drive.
        
        Args:
            drive_letter: Drive letter (e.g., 'C')
            
        Returns:
            Dictionary with drive info or None
        """
        try:
            drive_path = f"{drive_letter}:\\"
            
            # Get drive type
            drive_type = win32api.GetDriveType(drive_path)
            type_names = {
                win32con.DRIVE_UNKNOWN: "Unknown",
                win32con.DRIVE_NO_ROOT_DIR: "Invalid",
                win32con.DRIVE_REMOVABLE: "Removable",
                win32con.DRIVE_FIXED: "Fixed",
                win32con.DRIVE_REMOTE: "Network",
                win32con.DRIVE_CDROM: "CD-ROM",
                win32con.DRIVE_RAMDISK: "RAM Disk",
            }
            
            # Get volume information
            try:
                volume_name, _, _, _, fs_name = win32api.GetVolumeInformation(drive_path)
            except pywintypes.error:
                volume_name = ""
                fs_name = ""
            
            # Get disk space
            try:
                free_bytes, total_bytes, total_free_bytes = win32api.GetDiskFreeSpaceEx(drive_path)
            except pywintypes.error:
                free_bytes = total_bytes = total_free_bytes = 0
            
            return {
                "letter": drive_letter,
                "type": type_names.get(drive_type, "Unknown"),
                "volume_name": volume_name,
                "file_system": fs_name,
                "total_bytes": total_bytes,
                "free_bytes": free_bytes,
                "used_bytes": total_bytes - free_bytes,
            }
        except Exception:
            return None
    
    @staticmethod
    def show_in_explorer(path: Path) -> bool:
        """
        Show file or directory in Windows Explorer and select it.
        
        Args:
            path: Path to show
            
        Returns:
            True if successful
        """
        try:
            import subprocess
            subprocess.Popen(['explorer', '/select,', str(path)])
            return True
        except Exception:
            return False
