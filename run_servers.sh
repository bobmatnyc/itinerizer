#!/bin/bash

# Itinerizer - Run both API and Web UI servers
# This script starts both the FastAPI backend and Flask frontend

echo "Starting Itinerizer Services..."
echo "================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

# Function to cleanup on exit
cleanup() {
    echo -e "\n${YELLOW}Shutting down servers...${NC}"
    kill $API_PID $UI_PID 2>/dev/null
    exit 0
}

# Set trap for cleanup
trap cleanup INT TERM

# Start API server
echo -e "${GREEN}Starting FastAPI backend on port 8000...${NC}"
python3 sample-code/travel-api-server.py &
API_PID=$!
sleep 2

# Check if API server started
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${RED}Failed to start API server${NC}"
    exit 1
fi

echo -e "${GREEN}✓ API server running at http://localhost:8000${NC}"
echo -e "  API Docs: http://localhost:8000/docs"

# Start Web UI server
echo -e "${GREEN}Starting Flask Web UI on port 5000...${NC}"
cd web_ui
python3 app.py &
UI_PID=$!
cd ..
sleep 2

echo -e "${GREEN}✓ Web UI running at http://localhost:5000${NC}"

echo -e "\n${YELLOW}================================${NC}"
echo -e "${YELLOW}Itinerizer is ready!${NC}"
echo -e "${YELLOW}================================${NC}"
echo -e "Web UI:   ${GREEN}http://localhost:5000${NC}"
echo -e "API Docs: ${GREEN}http://localhost:8000/docs${NC}"
echo -e "\nPress Ctrl+C to stop all servers"

# Wait for servers
wait $API_PID $UI_PID