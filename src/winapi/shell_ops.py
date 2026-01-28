"""
Windows shell operations using pywin32.
"""

import shutil
import struct
import subprocess
from pathlib import Path

import pywintypes
import win32api
import win32clipboard
import win32com.client
import win32con
from send2trash import send2trash as _send2trash
from win32com.shell import shell, shellcon  # type: ignore


class ShellOperations:
    """
    Windows shell operations wrapper.

    Attributes:
        None
    """

    @staticmethod
    def get_file_icon(file_path: Path, large: bool = False) -> int | None:
        """
        Get the system icon for a file or directory.

        Args:
            file_path: Path to file or directory
            large: If True, get large icon; otherwise small icon

        Returns:
            Icon handle or None if failed
        """
        try:

            flags = shellcon.SHGFI_ICON
            if large:
                flags |= shellcon.SHGFI_LARGEICON
            else:
                flags |= shellcon.SHGFI_SMALLICON

            ret, info = shell.SHGetFileInfo(str(file_path), 0, flags)

            if ret:
                return info[0]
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

            ret, info = shell.SHGetFileInfo(str(file_path), 0, shellcon.SHGFI_TYPENAME)

            if ret and len(info) > 2:
                return info[2]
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

            shell.ShellExecuteEx(
                fMask=shellcon.SEE_MASK_INVOKEIDLIST,
                lpVerb="properties",
                lpFile=str(file_path),
                nShow=win32con.SW_SHOW,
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
    def copy_to_clipboard(paths) -> bool:
        """
        Copy files/folders to Windows clipboard.

        Args:
            paths: Single path (Path object or string) or list of paths

        Returns:
            True if successful
        """
        try:
            if isinstance(paths, (str, Path)):
                paths = [paths]

            file_list = [str(Path(p).resolve()) for p in paths]

            data_content = "\0".join(file_list) + "\0\0"
            dropfiles_header = struct.pack("I IIII", 20, 0, 0, 0, 1)
            data = dropfiles_header + data_content.encode("utf-16le")

            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()

            win32clipboard.SetClipboardData(win32clipboard.CF_HDROP, data)

            win32clipboard.CloseClipboard()
            return True
        except Exception:
            return False

    @staticmethod
    def cut_to_clipboard(paths) -> bool:
        """
        Cut files/folders to Windows clipboard.

        Args:
            paths: Single path (Path object or string) or list of paths

        Returns:
            True if successful
        """
        try:
            if isinstance(paths, (str, Path)):
                paths = [paths]

            file_list = [str(Path(p).resolve()) for p in paths]

            data_content = "\0".join(file_list) + "\0\0"
            dropfiles_header = struct.pack("I IIII", 20, 0, 0, 0, 1)
            data = dropfiles_header + data_content.encode("utf-16le")

            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()

            win32clipboard.SetClipboardData(win32clipboard.CF_HDROP, data)

            win32clipboard.SetClipboardData(
                win32clipboard.RegisterClipboardFormat("Preferred DropEffect"), struct.pack("i", 2)
            )

            win32clipboard.CloseClipboard()
            return True
        except Exception:
            return False

    @staticmethod
    def paste_from_clipboard(destination: Path) -> bool:
        """
        Paste files/folders from clipboard to destination.

        Args:
            destination: Destination directory path

        Returns:
            True if successful
        """
        try:
            win32clipboard.OpenClipboard()

            try:
                if not win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_HDROP):
                    return False

                file_list = win32clipboard.GetClipboardData(win32clipboard.CF_HDROP)

                is_cut = False
                try:
                    drop_effect_format = win32clipboard.RegisterClipboardFormat(
                        "Preferred DropEffect"
                    )
                    if win32clipboard.IsClipboardFormatAvailable(drop_effect_format):
                        effect_data = win32clipboard.GetClipboardData(drop_effect_format)
                        effect = struct.unpack("i", effect_data)[0]
                        is_cut = effect == 2
                except Exception:
                    pass

                destination = Path(destination)
                if not destination.is_dir():
                    return False

                for file_path in file_list:
                    if not file_path:
                        continue

                    source = Path(file_path)
                    if not source.exists():
                        continue

                    dest_path = destination / source.name

                    counter = 1
                    original_dest = dest_path
                    while dest_path.exists():
                        if source.is_file():
                            stem = original_dest.stem
                            suffix = original_dest.suffix
                            dest_path = destination / f"{stem} ({counter}){suffix}"
                        else:
                            dest_path = destination / f"{original_dest.name} ({counter})"
                        counter += 1

                    if is_cut:
                        shutil.move(str(source), str(dest_path))
                    else:
                        if source.is_file():
                            shutil.copy2(str(source), str(dest_path))
                        else:
                            shutil.copytree(str(source), str(dest_path))

                if is_cut:
                    win32clipboard.EmptyClipboard()

                return True

            finally:
                win32clipboard.CloseClipboard()

        except Exception:
            return False

    @staticmethod
    def get_clipboard_text() -> str | None:
        """
        Get text from Windows clipboard.

        Args:
            None

        Returns:
            Clipboard text or None
        """
        try:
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
        working_dir: Path | None = None,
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
    def get_drive_info(drive_letter: str) -> dict | None:
        """
        Get information about a drive.

        Args:
            drive_letter: Drive letter (e.g., 'C')

        Returns:
            Dictionary with drive info or None
        """
        try:
            drive_path = f"{drive_letter}:\\"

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

            try:
                volume_name, _, _, _, fs_name = win32api.GetVolumeInformation(drive_path)
            except pywintypes.error:
                volume_name = ""
                fs_name = ""

            try:
                free_bytes, total_bytes, total_free_bytes = win32api.GetDiskFreeSpaceEx(drive_path)
            except pywintypes.error:
                free_bytes = total_bytes = 0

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
            subprocess.Popen(["explorer", "/select,", str(path)])
            return True
        except Exception:
            return False

    @staticmethod
    def check_clipboard_has_files() -> bool:
        """
        Check if clipboard contains files.

        Args:
            None

        Returns:
            True if clipboard has files, False otherwise
        """
        try:
            win32clipboard.OpenClipboard()
            try:
                has_files = win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_HDROP)
                return has_files
            finally:
                win32clipboard.CloseClipboard()
        except Exception:
            return False
