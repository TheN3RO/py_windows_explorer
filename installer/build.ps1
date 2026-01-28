# Build script for WiX Installer
# Requires: WiX Toolset 6.0.2+ installed
# Usage: .\installer\build.ps1

param(
    [string]$Version = "1.0.0.0"
)

$ErrorActionPreference = "Stop"

Write-Host "Building Python Windows Explorer MSI Installer..." -ForegroundColor Cyan

# Check if WiX is installed
$wixPath = (Get-Command wix.exe -ErrorAction SilentlyContinue).Source
if (-not $wixPath) {
    Write-Host "ERROR: WiX Toolset not found. Please install WiX Toolset 6.0+" -ForegroundColor Red
    Write-Host "Download from: https://wixtoolset.org/downloads/" -ForegroundColor Yellow
    exit 1
}

Write-Host "Found WiX at: $wixPath" -ForegroundColor Green

# Check if PyInstaller executable exists
$exePath = Join-Path $PSScriptRoot "..\dist\PyWindowsExplorer.exe"
if (-not (Test-Path $exePath)) {
    Write-Host "ERROR: PyWindowsExplorer.exe not found at $exePath" -ForegroundColor Red
    Write-Host "Please build the executable first using:" -ForegroundColor Yellow
    Write-Host "  pyinstaller WindowsExplorer.spec --clean --noconfirm" -ForegroundColor Yellow
    exit 1
}

Write-Host "Found executable: $exePath" -ForegroundColor Green

# Change to installer directory
Push-Location $PSScriptRoot

try {
    # Clean previous builds
    Write-Host "`nCleaning previous builds..." -ForegroundColor Cyan
    Remove-Item -Path "*.wixobj" -ErrorAction SilentlyContinue
    Remove-Item -Path "*.wixpdb" -ErrorAction SilentlyContinue
    Remove-Item -Path "*.msi" -ErrorAction SilentlyContinue

    # Build the MSI
    Write-Host "`nCompiling WiX source..." -ForegroundColor Cyan
    wix build Product.wxs -ext WixToolset.UI.wixext -out "PyWindowsExplorer-$Version.msi"

    if ($LASTEXITCODE -eq 0) {
        Write-Host "`nMSI installer created successfully!" -ForegroundColor Green
        Write-Host "Location: $PSScriptRoot\PyWindowsExplorer-$Version.msi" -ForegroundColor Green
        Write-Host "`nInstaller features:" -ForegroundColor Cyan
        Write-Host "  - Main application (always installed)" -ForegroundColor White
        Write-Host "  - Context menu integration (optional, selected by default)" -ForegroundColor White
        Write-Host "  - Run at startup (optional, not selected by default)" -ForegroundColor White
        Write-Host "  - CLI command 'pyex' (optional, selected by default)" -ForegroundColor White
    } else {
        Write-Host "`nBuild failed with exit code $LASTEXITCODE" -ForegroundColor Red
        exit $LASTEXITCODE
    }
} finally {
    Pop-Location
}
