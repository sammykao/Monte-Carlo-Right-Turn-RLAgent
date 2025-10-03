# Monte Carlo Racetrack Agent - Complete Setup & Run Script
# For Windows PowerShell
# This script handles setup (if needed) and runs the pygame application


Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "Monte Carlo Racetrack Agent" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan

# Check if Python is installed
try {
    $pythonVersion = python --version 2>$null
    if ($LASTEXITCODE -ne 0) {
        throw "Python not found"
    }
    Write-Host "Python detected: $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8 or higher:" -ForegroundColor Yellow
    Write-Host "1. Download from: https://python.org" -ForegroundColor Yellow
    Write-Host "2. During installation, check 'Add Python to PATH'" -ForegroundColor Yellow
    Write-Host "3. Restart PowerShell after installation" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if pip is installed
try {
    pip --version >$null 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "pip not found"
    }
    Write-Host "pip detected" -ForegroundColor Green
}
catch {
    Write-Host "Error: pip is not installed" -ForegroundColor Red
    Write-Host "Installing pip..." -ForegroundColor Yellow
    python -m ensurepip --upgrade
}

# Check if virtual environment exists
if (-not (Test-Path "venv")) {
    Write-Host ""
    Write-Host "Setting up virtual environment and dependencies..." -ForegroundColor Yellow
    Write-Host "This may take a few minutes..." -ForegroundColor Yellow
    Write-Host ""
    
    # Create virtual environment
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "Virtual environment created" -ForegroundColor Green
    
    # Activate virtual environment
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    & "venv\Scripts\Activate.ps1"
    
    # Upgrade pip
    Write-Host "Upgrading pip..." -ForegroundColor Yellow
    python -m pip install --upgrade pip
    
    # Install requirements
    Write-Host "Installing required packages..." -ForegroundColor Yellow
    pip install -r requirements.txt
    
    # Verify installation
    Write-Host "Verifying installation..." -ForegroundColor Yellow
    python -c "
import pygame
import numpy
import pydantic
print('All packages imported successfully')
print(f'Pygame version: {pygame.version.ver}')
"
    
    Write-Host ""
    Write-Host "Setup completed successfully!" -ForegroundColor Green
    Write-Host "Virtual environment and all dependencies are ready." -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "Virtual environment already exists" -ForegroundColor Green
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    & "venv\Scripts\Activate.ps1"
}

# Check if race_agent_gui.py exists
if (-not (Test-Path "race_agent_gui.py")) {
    Write-Host "Error: race_agent_gui.py not found!" -ForegroundColor Red
    Write-Host "Please make sure you're in the correct directory" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "Starting Monte Carlo Racetrack Agent..." -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "Game window will open with the racetrack visualization" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the application" -ForegroundColor Yellow
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host ""

# Run the pygame application
python race_agent_gui.py
