# Test Runner Script for Python Windows Explorer
# Run this script to execute tests and code quality checks

Write-Host "Python Windows Explorer - Test Suite" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "WARNING: Virtual environment not activated!" -ForegroundColor Yellow
    Write-Host "Run: venv\Scripts\Activate.ps1" -ForegroundColor Yellow
    Write-Host ""
}

# Function to run command and check result
function Run-Check {
    param (
        [string]$Name,
        [string]$Command
    )
    
    Write-Host "Running $Name..." -ForegroundColor Green
    Invoke-Expression $Command
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[PASS] $Name passed" -ForegroundColor Green
    } else {
        Write-Host "[FAIL] $Name failed" -ForegroundColor Red
        return $false
    }
    Write-Host ""
    return $true
}

# Menu
Write-Host "Select test option:" -ForegroundColor Cyan
Write-Host "1. Run all tests with coverage"
Write-Host "2. Run unit tests only"
Write-Host "3. Run code quality checks (ruff + pylint)"
Write-Host "4. Run full pre-deployment check"
Write-Host "5. Quick test (no coverage)"
Write-Host "6. Format code with Black"
Write-Host ""

$choice = Read-Host "Enter choice (1-6)"

switch ($choice) {
    "1" {
        Write-Host "`nRunning all tests with coverage report..." -ForegroundColor Cyan
        pytest --cov=src --cov-report=html --cov-report=term-missing
        Write-Host "`nCoverage report generated: htmlcov\index.html" -ForegroundColor Green
        break
    }
    "2" {
        Write-Host "`nRunning unit tests only..." -ForegroundColor Cyan
        pytest tests/unit -v
        break
    }
    "3" {
        Write-Host "`nRunning code quality checks..." -ForegroundColor Cyan
        $result1 = Run-Check "Ruff linting" ".\venv\Scripts\python.exe -m ruff check src/"
        $result2 = Run-Check "Pylint analysis" ".\venv\Scripts\python.exe -m pylint src/ --recursive=y"
        break
    }
    "4" {
        Write-Host "`nRunning full pre-deployment check..." -ForegroundColor Cyan
        Write-Host "This may take a few minutes..." -ForegroundColor Yellow
        Write-Host ""
        
        $allPassed = $true
        
        $result = Run-Check "Tests with coverage" "pytest --cov=src --cov-report=term-missing"
        $allPassed = $allPassed -and $result
        
        $result = Run-Check "Ruff linting" ".\venv\Scripts\python.exe -m ruff check src/"
        $allPassed = $allPassed -and $result
        
        $result = Run-Check "Pylint analysis" ".\venv\Scripts\python.exe -m pylint src/ --recursive=y"
        $allPassed = $allPassed -and $result
        
        $result = Run-Check "Type checking" ".\venv\Scripts\python.exe -m mypy src/ --ignore-missing-imports"
        $allPassed = $allPassed -and $result
        
        $result = Run-Check "Code formatting" ".\venv\Scripts\python.exe -m black --check src/"
        $allPassed = $allPassed -and $result
        
        if ($allPassed) {
            Write-Host "`n[PASS] All checks passed! Ready for deployment." -ForegroundColor Green
        } else {
            Write-Host "`n[FAIL] Some checks failed. Please fix issues before deployment." -ForegroundColor Red
        }
        break
    }
    "5" {
        Write-Host "`nRunning quick tests..." -ForegroundColor Cyan
        pytest -v
        break
    }
    "6" {
        Write-Host "`nFormatting code with Black..." -ForegroundColor Cyan
        .\venv\Scripts\python.exe -m black src/
        Write-Host "[PASS] Code formatted" -ForegroundColor Green
        break
    }
    default {
        Write-Host "Invalid choice" -ForegroundColor Red
        break
    }
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
