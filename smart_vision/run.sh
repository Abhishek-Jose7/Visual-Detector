#!/bin/bash
# Quick start script for Smart Vision Assistant on Linux/macOS

echo "============================================================"
echo " Smart Vision Assistant - Launcher"
echo "============================================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found!"
    echo "Please install Python 3.8 or higher."
    exit 1
fi

echo "Starting Smart Vision Assistant..."
echo ""
echo "Press Ctrl+C or 'q' in the window to quit."
echo ""

# Run the application
python3 main.py

echo ""
echo "Application closed."

