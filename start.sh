#!/bin/bash

echo "Starting DNS & Email Deliverability Monitoring Platform..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "Python version: $(python3 --version)"

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 is not installed"
    exit 1
fi

# Install dependencies
echo ""
echo "Installing dependencies..."
pip3 install -r requirements.txt

# Create data directory if it doesn't exist
mkdir -p data

echo ""
echo "Starting Flask application..."
echo "Access the dashboard at: http://localhost:5000"
echo ""
python3 app.py
