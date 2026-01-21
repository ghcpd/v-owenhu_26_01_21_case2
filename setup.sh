#!/bin/bash

# Setup script for Linux/macOS
echo "=== Security Audit Environment Setup ==="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p documents
mkdir -p logs

# Set environment variables (example - modify as needed)
echo ""
echo "Setting environment variables..."
export MASTER_KEY="test_key_for_development_32bytes"
export DB_NAME="app_vault.db"
export DB_USER="test_user"
export DB_PASS="test_password"
export SYNC_TOKEN="test_sync_token_abc123"

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Environment variables have been set for this session."
echo "To persist them, add them to your ~/.bashrc or ~/.zshrc:"
echo ""
echo "export MASTER_KEY=\"your_secure_key_here\""
echo "export DB_USER=\"your_db_user\""
echo "export DB_PASS=\"your_db_password\""
echo "export SYNC_TOKEN=\"your_sync_token\""
echo ""
echo "You can now run tests with: ./run_test.sh"
echo "Or use auto_test.py for automatic testing: python auto_test.py"
