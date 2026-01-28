@echo off
REM Build script for PyWindowsExplorer
REM Builds executable with PyInstaller and creates MSI with WiX Toolset

echo ================================================
echo Building PyWindowsExplorer
echo ================================================
echo.

REM Step 1: Clean previous builds
echo [1/4] Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist installer.wixobj del /q installer.wixobj
if exist *.msi del /q *.msi
echo     Done.
echo.

REM Step 2: Build executable with PyInstaller
echo [2/4] Building executable with PyInstaller...
pyinstaller WindowsExplorer.spec --clean --noconfirm
if errorlevel 1 (
    echo     ERROR: PyInstaller build failed!
    pause
    exit /b 1
)
echo     Done. Executable created at: dist\PyWindowsExplorer.exe
echo.

REM Step 3: Compile WiX source
echo [3/4] Compiling WiX installer source...
candle installer.wxs -out installer.wixobj
if errorlevel 1 (
    echo     ERROR: WiX compilation failed!
    echo     Make sure WiX Toolset is installed and in PATH
    pause
    exit /b 1
)
echo     Done.
echo.

REM Step 4: Link and create MSI
echo [4/4] Creating MSI installer...
light installer.wixobj -out PyWindowsExplorer-1.0.0.msi -ext WixUIExtension
if errorlevel 1 (
    echo     ERROR: MSI creation failed!
    pause
    exit /b 1
)
echo     Done. MSI installer created: PyWindowsExplorer-1.0.0.msi
echo.

REM Clean up intermediate files
echo Cleaning up intermediate files...
del /q installer.wixobj
if exist dist\PyWindowsExplorer.exe.manifest del /q dist\PyWindowsExplorer.exe.manifest

echo.
echo ================================================
echo Build Complete!
echo ================================================
echo.
echo Executable: dist\PyWindowsExplorer.exe
echo Installer:  PyWindowsExplorer-1.0.0.msi
echo.
echo You can now:
echo   1. Test the executable: dist\PyWindowsExplorer.exe
echo   2. Test the installer: PyWindowsExplorer-1.0.0.msi
echo.
pause
