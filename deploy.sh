#!/bin/bash

# CNG Station Search System - Deployment Script
# This script helps deploy the application to various platforms

set -e

echo "=========================================="
echo "CNG Station Search - Deployment Script"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to deploy locally
deploy_local() {
    echo -e "${GREEN}Deploying locally...${NC}"
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    source venv/bin/activate
    pip install -r requirements.txt
    
    echo -e "${GREEN}Starting server...${NC}"
    echo "Server will be available at http://localhost:8000"
    echo "Press Ctrl+C to stop"
    echo ""
    
    python3 api_server.py
}

# Function to deploy with Docker
deploy_docker() {
    echo -e "${GREEN}Deploying with Docker...${NC}"
    
    if ! command_exists docker; then
        echo -e "${RED}Error: Docker is not installed${NC}"
        echo "Please install Docker: https://docs.docker.com/get-docker/"
        exit 1
    fi
    
    echo "Building Docker image..."
    docker build -t cng-station-search .
    
    echo "Starting container..."
    docker run -d \
        -p 8000:8000 \
        --name cng-search \
        --restart unless-stopped \
        -v "$(pwd)/ro_names_only.csv:/app/ro_names_only.csv:ro" \
        -v "$(pwd)/geocoding_cache.json:/app/geocoding_cache.json" \
        cng-station-search
    
    echo -e "${GREEN}Container started!${NC}"
    echo "Server available at http://localhost:8000"
    echo "View logs: docker logs -f cng-search"
    echo "Stop: docker stop cng-search"
}

# Function to deploy with Docker Compose
deploy_docker_compose() {
    echo -e "${GREEN}Deploying with Docker Compose...${NC}"
    
    if ! command_exists docker-compose; then
        echo -e "${RED}Error: Docker Compose is not installed${NC}"
        exit 1
    fi
    
    docker-compose up -d --build
    
    echo -e "${GREEN}Deployed!${NC}"
    echo "Server available at http://localhost:8000"
    echo "View logs: docker-compose logs -f"
    echo "Stop: docker-compose down"
}

# Function to deploy to Heroku
deploy_heroku() {
    echo -e "${GREEN}Deploying to Heroku...${NC}"
    
    if ! command_exists heroku; then
        echo -e "${RED}Error: Heroku CLI is not installed${NC}"
        echo "Install from: https://devcenter.heroku.com/articles/heroku-cli"
        exit 1
    fi
    
    # Check if already a git repo
    if [ ! -d ".git" ]; then
        echo "Initializing git repository..."
        git init
        git add .
        git commit -m "Initial commit"
    fi
    
    # Check if heroku remote exists
    if ! git remote | grep -q heroku; then
        echo "Creating Heroku app..."
        heroku create
    fi
    
    echo "Deploying to Heroku..."
    git push heroku main
    
    echo -e "${GREEN}Deployed to Heroku!${NC}"
    heroku open
}

# Function to setup systemd service
setup_systemd() {
    echo -e "${GREEN}Setting up systemd service...${NC}"
    
    if [ "$EUID" -ne 0 ]; then
        echo -e "${RED}Error: This requires sudo privileges${NC}"
        exit 1
    fi
    
    WORK_DIR=$(pwd)
    USER=$(whoami)
    
    SERVICE_FILE="/etc/systemd/system/cng-search.service"
    
    cat > "$SERVICE_FILE" << EOF
[Unit]
Description=CNG Station Search API
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$WORK_DIR
Environment="PATH=/usr/bin:/usr/local/bin"
ExecStart=/usr/bin/python3 $WORK_DIR/api_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
    
    systemctl daemon-reload
    systemctl enable cng-search
    systemctl start cng-search
    
    echo -e "${GREEN}Service installed and started!${NC}"
    echo "Status: systemctl status cng-search"
    echo "Logs: journalctl -u cng-search -f"
}

# Main menu
echo "Select deployment option:"
echo "1) Local deployment"
echo "2) Docker"
echo "3) Docker Compose"
echo "4) Heroku"
echo "5) Systemd service (Linux)"
echo "6) Exit"
echo ""
read -p "Enter choice [1-6]: " choice

case $choice in
    1)
        deploy_local
        ;;
    2)
        deploy_docker
        ;;
    3)
        deploy_docker_compose
        ;;
    4)
        deploy_heroku
        ;;
    5)
        setup_systemd
        ;;
    6)
        echo "Exiting..."
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

