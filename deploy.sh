#!/bin/bash

# Automated cPanel Deployment Script for Diagnostic Platform
# Domain: 420andgames.shop
# Usage: bash deploy.sh

set -e  # Exit on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
DOMAIN="420andgames.shop"
APP_DIR="$HOME/public_html/diagnostic-platform"
VENV_DIR="$APP_DIR/.venv"
PYTHON_VERSION="3.9"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Diagnostic Platform - cPanel Deployment Script              ║${NC}"
echo -e "${BLUE}║   Domain: $DOMAIN                                  ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"

# Step 1: Create Application Directory
echo -e "${YELLOW}[1/8] Creating application directory...${NC}"
if [ ! -d "$APP_DIR" ]; then
    mkdir -p "$APP_DIR"
    echo -e "${GREEN}✓ Directory created: $APP_DIR${NC}"
else
    echo -e "${GREEN}✓ Directory already exists: $APP_DIR${NC}"
fi

# Step 2: Create subdirectories
echo -e "${YELLOW}[2/8] Creating subdirectories...${NC}"
mkdir -p "$APP_DIR/backend"
mkdir -p "$APP_DIR/frontend"
mkdir -p "$APP_DIR/config"
mkdir -p "$APP_DIR/logs"
mkdir -p "$APP_DIR/tmp"
echo -e "${GREEN}✓ Subdirectories created${NC}"

# Step 3: Check Python version
echo -e "${YELLOW}[3/8] Checking Python version...${NC}"
PYTHON_CMD=$(which python3)
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python3 not found. Please install Python 3.9+${NC}"
    exit 1
fi

PYTHON_VERSION_FULL=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓ Python $PYTHON_VERSION_FULL found at $PYTHON_CMD${NC}"

# Step 4: Create Virtual Environment
echo -e "${YELLOW}[4/8] Creating Python virtual environment...${NC}"
cd "$APP_DIR"

if [ ! -d "$VENV_DIR" ]; then
    $PYTHON_CMD -m venv "$VENV_DIR"
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Step 5: Install Python Dependencies
echo -e "${YELLOW}[5/8] Installing Python dependencies...${NC}"
pip install --upgrade pip setuptools wheel > /dev/null 2>&1

if [ -f "$APP_DIR/requirements.txt" ]; then
    pip install -r "$APP_DIR/requirements.txt"
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${YELLOW}⚠ requirements.txt not found. Installing essential packages...${NC}"
    pip install fastapi uvicorn gunicorn psycopg2-binary sqlalchemy python-jose pydantic
    echo -e "${GREEN}✓ Essential packages installed${NC}"
fi

# Step 6: Create Environment File
echo -e "${YELLOW}[6/8] Creating .env configuration file...${NC}"
if [ ! -f "$APP_DIR/.env" ]; then
    cat > "$APP_DIR/.env" << 'EOF'
# Application Settings
ENV=production
APP_NAME=DiagnosticPlatform
DEBUG=False

# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_USER=diagnostic_user
DB_PASSWORD=CHANGE_ME_SECURE_PASSWORD
DB_NAME=diagnostic_platform

# API Settings
API_HOST=0.0.0.0
API_PORT=8000
API_URL=https://420andgames.shop/api
FRONTEND_URL=https://420andgames.shop

# Security
SECRET_KEY=your-secret-key-change-this-to-random-32-chars
JWT_SECRET=your-jwt-secret-change-this-to-random-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
CORS_ORIGINS=["https://420andgames.shop"]

# Logging
LOG_LEVEL=info
LOG_FILE=./logs/app.log
EOF
    chmod 600 "$APP_DIR/.env"
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}⚠ IMPORTANT: Edit .env file with your database credentials${NC}"
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi

# Step 7: Create WSGI Entry Point
echo -e "${YELLOW}[7/8] Creating WSGI entry point...${NC}"
cat > "$APP_DIR/wsgi.py" << 'EOF'
"""WSGI entry point for production deployment"""
from backend.app.main import app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)
EOF
echo -e "${GREEN}✓ WSGI entry point created${NC}"

# Step 8: Create Startup Script
echo -e "${YELLOW}[8/8] Creating startup script...${NC}"
cat > "$APP_DIR/run.sh" << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
source .venv/bin/activate
export PYTHONUNBUFFERED=1
mkdir -p logs
gunicorn -w 4 -b 0.0.0.0:8000 --timeout 120 \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log \
  --log-level info \
  wsgi:app
EOF
chmod +x "$APP_DIR/run.sh"
echo -e "${GREEN}✓ Startup script created${NC}"

# Completion Message
echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║           ✓ Deployment Setup Complete!                        ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}Next Steps:${NC}"
echo -e "1. ${YELLOW}Edit .env file with your database credentials${NC}"
echo -e "   $ nano $APP_DIR/.env"
echo -e ""
echo -e "2. ${YELLOW}Create database (in cPanel or via psql)${NC}"
echo -e "   - Database name: diagnostic_platform"
echo -e "   - Username: diagnostic_user"
echo -e ""
echo -e "3. ${YELLOW}Initialize database schema${NC}"
echo -e "   $ cd $APP_DIR"
echo -e "   $ source .venv/bin/activate"
echo -e "   $ python -m backend.app.database_manager --init"
echo -e ""
echo -e "4. ${YELLOW}Test the application${NC}"
echo -e "   $ ./run.sh"
echo -e ""
echo -e "5. ${YELLOW}Configure web server (nginx/Apache)${NC}"
echo -e "   See CPANEL_DEPLOYMENT_GUIDE.md for configuration"
echo -e ""
echo -e "6. ${YELLOW}Deploy frontend${NC}"
echo -e "   Build React/Vue and copy to public_html"
echo ""
echo -e "${BLUE}Documentation:${NC}"
echo -e "See ${YELLOW}CPANEL_DEPLOYMENT_GUIDE.md${NC} in project root for detailed instructions"
echo ""
