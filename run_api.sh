#!/bin/bash

# AAGCP-Vector API Quick Start (Linux/Mac)

echo "======================================"
echo "AAGCP-Vector API Server"
echo "======================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.9+"
    exit 1
fi

# Check if requirements are installed
python3 -c "import fastapi" 2>/dev/null
if [ $? -ne 0 ]; then
    echo ""
    echo "Installing dependencies..."
    pip install -r requirements-api.txt
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to install dependencies"
        exit 1
    fi
fi

echo ""
echo "Starting AAGCP-Vector API Server..."
echo ""
echo "API will be available at: http://localhost:8000"
echo "Interactive Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 -m uvicorn api:app --reload --host 0.0.0.0 --port 8000
