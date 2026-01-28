# Build Instructions for PyWindowsExplorer

This guide explains how to create an executable and MSI installer for PyWindowsExplorer.

## Prerequisites

### 1. Install WiX Toolset
Download and install WiX Toolset from: https://wixtoolset.org/releases/

- Download **WiX v3.11** or later (v3.x recommended)
- Install to default location
- WiX will be added to your PATH automatically

To verify installation, open PowerShell and run:
```powershell
candle -?
```

### 2. Install PyInstaller
```powershell
pip install pyinstaller
```

## Build Process

### Option 1: Automated Build (Recommended)

Simply run the build script:
```powershell
.\build.bat
```

This will:
1. Clean previous builds
2. Build the executable with PyInstaller
3. Create the MSI installer with WiX
4. Output: `PyWindowsExplorer-1.0.0.msi`

### Option 2: Manual Build

#### Step 1: Build Executable
```powershell
pyinstaller WindowsExplorer.spec --clean --noconfirm
```

This creates `dist\PyWindowsExplorer.exe` with all dependencies bundled.

#### Step 2: Test Executable
```powershell
.\dist\PyWindowsExplorer.exe
```

#### Step 3: Create MSI Installer
```powershell
# Compile WiX source
candle installer.wxs -out installer.wixobj

# Link and create MSI
light installer.wixobj -out PyWindowsExplorer-1.0.0.msi -ext WixUIExtension
```

## File Structure

```
py_windows_explorer/
├── WindowsExplorer.spec    # PyInstaller configuration
├── installer.wxs            # WiX installer configuration
├── version_info.txt         # Executable version information
├── build.bat               # Automated build script
├── src/
│   ├── main.py
│   └── assets/
│       ├── appicon.ico     # Application icon
│       └── icon/           # Button icons
└── dist/
    └── PyWindowsExplorer.exe
```

## Customization

### Change Version Number

1. Edit `version_info.txt` - update `filevers` and `prodvers`
2. Edit `installer.wxs` - update `Version` attribute in `<Product>` tag
3. Update MSI filename in `build.bat`

### Change Application Name

1. Edit `WindowsExplorer.spec` - update `name` in `EXE()` section
2. Edit `installer.wxs` - update `Name` in `<Product>` tag
3. Update references in `build.bat`

### Add File Associations

Edit `installer.wxs` and add to the `MainExecutable` component:

```xml
<ProgId Id="PyWindowsExplorer.File" Description="MyFileType">
  <Extension Id="ext">
    <Verb Id="open" Command="Open" TargetFile="PyWindowsExplorerEXE" Argument="&quot;%1&quot;" />
  </Extension>
</ProgId>
```

### Change Install Location

Default: `C:\Program Files\PyWindowsExplorer\`

To allow user selection, the WiX config already includes `WixUI_InstallDir`.

## Troubleshooting

### PyInstaller Issues

**Problem**: Assets not found when running executable
**Solution**: Verify `datas` in `WindowsExplorer.spec` includes all asset paths

**Problem**: Import errors for PyQt6/Pygments
**Solution**: Add missing modules to `hiddenimports` in spec file

### WiX Issues

**Problem**: "candle: command not found"
**Solution**: Install WiX Toolset and restart PowerShell

**Problem**: GUID errors
**Solution**: Generate new GUID at https://www.guidgenerator.com/ and update `UpgradeCode` in `installer.wxs`

**Problem**: File not found errors
**Solution**: Ensure `dist\PyWindowsExplorer.exe` exists before running WiX

## Testing

### Test Executable
```powershell
.\dist\PyWindowsExplorer.exe
```

### Test Installer
1. Double-click `PyWindowsExplorer-1.0.0.msi`
2. Follow installation wizard
3. Check Start Menu for shortcut
4. Check Desktop for shortcut
5. Run the installed application

### Uninstall
- Via Settings → Apps → PyWindowsExplorer
- Or run MSI again and choose "Remove"

## Distribution

The MSI file (`PyWindowsExplorer-1.0.0.msi`) is ready for distribution. Users can:
1. Download the MSI
2. Double-click to install
3. Follow the installation wizard

## Code Signing (Optional but Recommended)

For production releases, sign your executable and MSI:

```powershell
# Sign executable
signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com dist\PyWindowsExplorer.exe

# Sign MSI
signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com PyWindowsExplorer-1.0.0.msi
```

This prevents Windows SmartScreen warnings.
