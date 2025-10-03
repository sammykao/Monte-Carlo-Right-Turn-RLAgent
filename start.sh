#!/bin/bash

# Monte Carlo Racetrack Agent - Complete Setup & Run Script
# For macOS and Linux
# This script handles setup (if needed) and runs the pygame application

set -e  # Exit on any error

echo "=============================================="
echo "Monte Carlo Racetrack Agent"
echo "=============================================="

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check if Python 3 is installed
if ! command_exists python3; then
    echo "Error: python3 is not installed or not in PATH"
    echo "Please install Python 3.8 or higher:"
    echo "Ubuntu/Debian: sudo apt install python3 python3-pip python3-venv"
    echo "macOS: brew install python3"
    echo "Or download from: https://python.org"
    exit 1
fi

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo "Error: Python $python_version detected. Python $required_version or higher is required."
    echo "Please upgrade Python from https://python.org"
    exit 1
fi

echo "Python $python_version detected"

# Check if pip3 is installed
if ! command_exists pip3; then
    echo "Error: pip3 is not installed"
    echo "Installing pip..."
    python3 -m ensurepip --upgrade
fi

echo "pip3 detected"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "Setting up virtual environment and dependencies..."
    echo "This may take a few minutes..."
    echo ""
    
    # Create virtual environment
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created"
    
    # Activate virtual environment
    echo "Activating virtual environment..."
    source venv/bin/activate
    
    # Upgrade pip
    echo "Upgrading pip..."
    python -m pip install --upgrade pip
    
    # Install requirements
    echo "Installing required packages..."
    pip install -r requirements.txt
    
    # Verify installation
    echo "Verifying installation..."
    python -c "
import pygame
import numpy
import pydantic
print('All packages imported successfully')
print(f'Pygame version: {pygame.version.ver}')
"
    
    echo ""
    echo "Setup completed successfully!"
    echo "Virtual environment and all dependencies are ready."
    echo ""
else
    echo "Virtual environment already exists"
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Check if race_agent_gui.py exists
if [ ! -f "race_agent_gui.py" ]; then
    echo "Error: race_agent_gui.py not found!"
    echo "Please make sure you're in the correct directory"
    exit 1
fi

echo ""
echo "Starting Monte Carlo Racetrack Agent..."
echo "=============================================="
echo "Game window will open with the racetrack visualization"
echo "Press Ctrl+C to stop the application"
echo "=============================================="
echo ""

# Run the pygame application
python race_agent_gui.py
