@echo off
REM Python Explorer CLI Wrapper
REM Usage: pyex [path]
REM   pyex .           - Open current directory
REM   pyex "C:\Folder" - Open specific folder

setlocal

REM Get the installation directory (two levels up from this script)
set "INSTALL_DIR=%~dp0.."

REM If no argument provided, use current directory
if "%~1"=="" (
    set "TARGET_PATH=%CD%"
) else (
    set "TARGET_PATH=%~f1"
)

REM Launch Python Explorer with the target path
start "" "%INSTALL_DIR%\PyWindowsExplorer.exe" "%TARGET_PATH%"

endlocal
