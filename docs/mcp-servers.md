# MCP Server Inventory

## Architecture Note

MCP servers run locally on Mac and will be exposed to n8n Cloud via **Cloudflare Tunnel**.
Since MCP uses stdio protocol, we need an HTTP bridge to make them accessible over the network.

## Active MCP Servers

### apple-events (EventKit)
- **Location**: `../fradser/mcp-server-apple-events`
- **Status**: Ready (extended with additional fields)
- **Tools**:
  - `reminders_tasks` - CRUD for reminders
  - `reminders_lists` - CRUD for reminder lists
  - `calendar_events` - CRUD for calendar events
  - `calendar_calendars` - List calendars
- **Extended Fields** (your additions):
  - creationDate, lastModifiedDate, calendarItemExternalIdentifier
  - recurrenceRules (full EKRecurrenceRule support)
  - alarms (absolute, relative, location-based triggers)
  - structuredLocation (geofencing)
  - attachments, attendees
- **Permissions Required**: Reminders Full Access, Calendar Full Access
- **Config**:
```json
{
  "apple-events": {
    "command": "node",
    "args": ["/Users/johngirard/projects/fradser/mcp-server-apple-events/bin/run.cjs"]
  }
}
```

### mac_messages_mcp (iMessage)
- **Location**: `/Users/johngirard/projects/minna/mcp-servers/mac_messages_mcp` (local clone)
- **Executable**: `/Users/johngirard/.local/bin/mac-messages-mcp`
- **Source**: https://github.com/carterlasalle/mac_messages_mcp
- **Status**: Installed (from local clone due to PyPI API issue)
- **Tools**:
  - Query message history (SQLite direct access)
  - Send messages (iMessage/SMS with fallback)
  - Contact management
  - Attachment processing
  - Group chat handling
- **Permissions Required**: Full Disk Access (for ~/Library/Messages/chat.db)
- **Config**:
```json
{
  "mac-messages": {
    "command": "/Users/johngirard/.local/bin/mac-messages-mcp",
    "args": []
  }
}
```

## n8n Native Integrations (No MCP needed)

### Gmail
- **Method**: n8n Gmail node
- **Capabilities**: Send, receive, search, labels, drafts
- **Auth**: Google OAuth2
- **Docs**: https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.gmail/

### Google Calendar
- **Method**: n8n Google Calendar node
- **Capabilities**: Events CRUD, calendar listing, availability
- **Auth**: Google OAuth2
- **Docs**: https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.googlecalendar/

### Telegram
- **Method**: n8n Telegram node
- **Capabilities**: Send/receive messages, bot commands
- **Auth**: Bot token from @BotFather
- **Docs**: https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.telegram/

## On Hold

### Routine.co
- **Status**: On hold
- **Notes**: Need to investigate API availability
- **Likely approach**: Custom MCP server if API exists

## Already Configured (Claude Desktop)

These are in your Claude Desktop config but may not be needed for Minna:

- `server-filesystem` - File access
- `server-github` - GitHub integration
- `mcp-server-notion` - Notion integration

## n8n Cloud Integration via Cloudflare Tunnel

Since n8n Cloud can't directly execute local MCP servers, we use:

1. **HTTP Bridge**: Local server that wraps MCP stdio protocol as HTTP endpoints
2. **Cloudflare Tunnel**: Exposes HTTP bridge to internet securely
3. **n8n HTTP Request Node**: Calls the exposed endpoints

### Setup Steps
1. Create HTTP bridge server (Python/Node) that spawns MCP processes
2. Install cloudflared: `brew install cloudflared`
3. Create tunnel: `cloudflared tunnel create minna-mcp`
4. Configure tunnel to route to local HTTP bridge
5. Use tunnel URL in n8n Cloud HTTP Request nodes

See: PLANNING.md for detailed setup checklist
