#!/bin/bash
# Start MCP HTTP Bridge Server

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Load environment variables if .env exists
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

# Default values
export MCP_BRIDGE_PORT=${MCP_BRIDGE_PORT:-8765}
export MCP_BRIDGE_API_KEY=${MCP_BRIDGE_API_KEY:-change-me-in-production}

# Check if running in virtual environment
if [ -z "$VIRTUAL_ENV" ]; then
    if [ -d "venv" ]; then
        source venv/bin/activate
    else
        echo "Warning: No virtual environment found. Run 'python -m venv venv && source venv/bin/activate && pip install -r requirements.txt' first."
    fi
fi

echo "Starting MCP HTTP Bridge on port $MCP_BRIDGE_PORT..."
python server.py
