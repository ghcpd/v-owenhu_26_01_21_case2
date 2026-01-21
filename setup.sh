#!/bin/bash
# setup.sh - Environment Setup Script for Linux/macOS
# This script sets up the Python environment and dependencies

set -e

echo "=========================================="
echo "  Secure Document Manager - Setup Script"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
    PIP_CMD=pip3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
    PIP_CMD=pip
else
    echo -e "${RED}Error: Python is not installed${NC}"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1)
echo -e "${GREEN}Found: $PYTHON_VERSION${NC}"

# Create virtual environment (optional but recommended)
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv venv
    echo -e "${GREEN}Virtual environment created${NC}"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

# Create necessary directories
echo ""
echo "Creating required directories..."
mkdir -p documents
mkdir -p logs

# Set up environment variables template
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env template file..."
    cat > .env << 'EOF'
# Environment Variables for Secure Document Manager
# IMPORTANT: Replace these values with secure secrets in production!

export MASTER_KEY="your-32-character-secret-key!!"
export SYNC_TOKEN="your-sync-token-here"
export DB_NAME="app_vault.db"
export DB_USER="app_user"
export DB_PASS="secure_password"
EOF
    echo -e "${YELLOW}Created .env file - Please update with secure values!${NC}"
fi

# Make scripts executable
echo ""
echo "Setting script permissions..."
chmod +x run_test.sh 2>/dev/null || true
chmod +x setup.sh 2>/dev/null || true

echo ""
echo "=========================================="
echo -e "${GREEN}  Setup Complete!${NC}"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Update .env with secure values"
echo "  2. Source environment: source .env"
echo "  3. Run tests: ./run_test.sh"
echo "  4. Or use auto_test.py: python auto_test.py"
echo ""
