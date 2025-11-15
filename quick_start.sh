#!/bin/bash

# CNG Station Search System - Quick Start Script

echo "=========================================="
echo "CNG Station Search System - Quick Start"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 is not installed. Please install pip3 first."
    exit 1
fi

echo "Step 1: Installing dependencies..."
pip3 install -r requirements.txt

echo ""
echo "Step 2: Starting API server..."
echo "The server will start on http://localhost:8000"
echo "API documentation will be available at http://localhost:8000/docs"
echo ""
echo "To use the web interface:"
echo "1. Open web_interface.html in your browser"
echo "2. Make sure the API server is running"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 api_server.py

