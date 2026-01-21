# MCP HTTP Bridge

HTTP bridge server that exposes MCP (Model Context Protocol) servers as REST endpoints for n8n Cloud integration.

## Overview

MCP servers communicate via stdio (JSON-RPC over stdin/stdout), but n8n Cloud needs HTTP endpoints. This bridge:

1. Spawns and manages MCP server processes
2. Maintains persistent connections for performance
3. Translates HTTP requests to MCP JSON-RPC protocol
4. Provides API key authentication for security

## Supported MCP Servers

- **apple-events**: Calendar, Reminders (via EventKit)
- **mac-messages**: iMessage/SMS (via Messages.app database)

## Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env to set your API key

# Start the server
./start.sh
```

## Configuration

Environment variables (set in `.env`):

- `MCP_BRIDGE_API_KEY` - API key for authentication (required)
- `MCP_BRIDGE_PORT` - Server port (default: 8765)

## API Endpoints

All endpoints except `/health` require the `X-API-Key` header.

### Health Check
```
GET /health
```

### List Servers
```
GET /servers
```

### List Tools
```
GET /{server}/tools
```

### Call Tool
```
POST /{server}/tools/{tool_name}
Content-Type: application/json

{
  "arguments": { ... }
}
```

## Examples

```bash
API_KEY="your-api-key"

# Health check
curl http://localhost:8765/health

# List available servers
curl -H "X-API-Key: $API_KEY" http://localhost:8765/servers

# List tools for mac-messages
curl -H "X-API-Key: $API_KEY" http://localhost:8765/mac-messages/tools

# Get recent messages
curl -X POST \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"arguments": {"hours": 24}}' \
  http://localhost:8765/mac-messages/tools/tool_get_recent_messages

# List reminder lists
curl -X POST \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"arguments": {"action": "read"}}' \
  http://localhost:8765/apple-events/tools/reminders_lists
```

## Cloudflare Tunnel

To expose the bridge to n8n Cloud:

```bash
# Create tunnel (one-time)
cloudflared tunnel create minna-mcp

# Route traffic
cloudflared tunnel route dns minna-mcp mcp.johngirard.com

# Run tunnel
cloudflared tunnel run --url http://localhost:8765 minna-mcp
```

## Permissions

The terminal running this server needs:

- **Full Disk Access** - For Messages database access
- **Reminders Access** - For apple-events reminders
- **Calendar Access** - For apple-events calendar

Grant these in System Settings > Privacy & Security.
