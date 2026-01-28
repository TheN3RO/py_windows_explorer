# MSI Installer for Python Windows Explorer

This directory contains the WiX Toolset configuration for building an MSI installer.

## Prerequisites

1. **WiX Toolset 6.0.2+** installed
   - Download: https://wixtoolset.org/downloads/
   - Verify installation: `wix.exe --version`

2. **Built executable**
   - Run `pyinstaller WindowsExplorer.spec --clean --noconfirm` from project root
   - Executable should be at `dist/PyWindowsExplorer.exe`

## Building the MSI

### Quick Build (Recommended)

```powershell
# From project root
.\installer\build.ps1

# Or with custom version
.\installer\build.ps1 -Version "1.2.3.0"
```

### Manual Build

```powershell
cd installer
wix build Product.wxs -out PyWindowsExplorer.msi
```

## Installer Features

The MSI includes these installation options:

### Core Features (Always Installed)
- ✓ Main application (`PyWindowsExplorer.exe`)
- ✓ Start Menu shortcut

### Optional Features (User Selectable)

**Context Menu Integration** (Default: ON)
- Adds "Open with Python Explorer" to folder right-click menus
- Works for directories, directory backgrounds, and drives
- Installs to HKCU (no admin required)

**Run at Startup** (Default: OFF)
- Starts application minimized to system tray when Windows boots
- Uses `--minimized` flag
- Registry: `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`

**CLI Command** (Default: ON)
- Adds `pyex` command to PATH
- Usage examples:
  - `pyex .` - Open current directory
  - `pyex C:\Users\Documents` - Open specific folder
  - `pyex "C:\Path With Spaces"` - Paths with spaces
- Adds `cli/` subfolder to user PATH

## Installation Locations

- **Program Files**: `C:\Program Files\PyWindowsExplorer\`
- **CLI Tools**: `C:\Program Files\PyWindowsExplorer\cli\`
- **Start Menu**: Programs → Python Explorer
- **Registry**: `HKCU\Software\TheN3RO\PyWindowsExplorer`

## Customization

### Change Version

Edit `Product.wxs` line 4:
```xml
<Package ... Version="1.0.0.0" ...>
```

Or use build script:
```powershell
.\build.ps1 -Version "2.0.0.0"
```

### Change Install Directory

Edit `Product.wxs` line 31:
```xml
<Directory Id="INSTALLFOLDER" Name="PyWindowsExplorer">
```

### Change Upgrade Code (Breaking Change)

⚠️ **Warning**: Changing the UpgradeCode creates a new product line. Existing installations won't auto-upgrade.

Edit `Product.wxs` line 5:
```xml
UpgradeCode="12345678-1234-1234-1234-123456789012"
```

Generate new GUID at: https://www.guidgenerator.com/

## Uninstallation

The MSI properly cleans up:
- ✓ Application files
- ✓ Start Menu shortcuts
- ✓ Registry entries (context menu, autostart)
- ✓ PATH modifications
- ✓ Configuration remains at `%LOCALAPPDATA%\PyWindowsExplorer` (user choice to delete)

To uninstall:
1. Windows Settings → Apps → Python Explorer → Uninstall
2. Or: Control Panel → Programs → Uninstall

## Testing

Test the MSI on a clean Windows VM to verify:
- Installation works without Python installed
- All features install correctly
- CLI command `pyex` works from any directory
- Context menu entries appear
- Autostart works (if selected)
- Uninstallation removes all components

## Troubleshooting

### "WiX not found"
- Ensure WiX Toolset 6.0+ is installed
- Restart PowerShell/terminal after installation
- Check PATH includes WiX directory

### "PyWindowsExplorer.exe not found"
- Build the executable first: `pyinstaller WindowsExplorer.spec --clean --noconfirm`
- Verify file exists at `dist/PyWindowsExplorer.exe`

### "LGHT0204: ICE validation errors"
- These are warnings and can usually be ignored
- Add `-sval` flag to suppress: `wix build Product.wxs -sval -out ...`

### "Context menu not appearing"
- Restart Windows Explorer: Task Manager → Windows Explorer → Restart
- Or log out and log back in

### "CLI command not working"
- Restart terminal to reload PATH
- Verify PATH includes: `C:\Program Files\PyWindowsExplorer\cli`
- Check with: `$env:PATH -split ';'`

## Advanced Configuration

### Silent Installation

```cmd
msiexec /i PyWindowsExplorer-1.0.0.0.msi /quiet /qn
```

### Install with Specific Features

```cmd
REM Install without context menu
msiexec /i PyWindowsExplorer.msi ADDLOCAL=ProductFeature,CLIFeature

REM Install with autostart enabled
msiexec /i PyWindowsExplorer.msi ADDLOCAL=ALL
```

Feature IDs:
- `ProductFeature` - Core app
- `ContextMenuFeature` - Context menu
- `AutostartFeature` - Run at startup
- `CLIFeature` - pyex command

### Logging Installation

```cmd
msiexec /i PyWindowsExplorer.msi /l*v install.log
```

## WiX Resources

- Documentation: https://wixtoolset.org/docs/
- Schema Reference: https://wixtoolset.org/docs/schema/
- Community: https://github.com/wixtoolset/issues
