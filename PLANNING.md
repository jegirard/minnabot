# Minna Deployment Plan

This document tracks all tasks needed to deploy Minna. Use this to resume work after context clears.

## Current Status

**Phase**: Phase 3 (Core Workflows)
**Last Updated**: 2026-01-21
**Next Steps**: Build Telegram Message Handler workflow (#1)

## Architecture Decision

**Switching to n8n Cloud + Cloudflare Tunnel**

- **n8n Cloud**: Hosted n8n instance (handles webhooks, public URLs)
- **Cloudflare Tunnel**: Exposes local MCP servers to n8n Cloud securely
- **Native n8n nodes**: Gmail, Google Calendar, Telegram (no OAuth headaches)
- **Local MCP servers**: apple-events, mac-messages (accessed via Cloudflare tunnel)

---

## Phase 1: Infrastructure Setup

### 1.1 MCP Servers
- [x] Install mac_messages_mcp (installed from local clone at `mcp-servers/mac_messages_mcp`)
- [x] Grant Full Disk Access to terminal for Messages DB access
- [x] Test mac-messages-mcp can read messages (verified: 327k messages accessible)
- [x] apple-events MCP already configured (at `../fradser/mcp-server-apple-events`)

### 1.2 n8n Setup
- [x] Install n8n locally (v2.4.4 installed globally)
- [x] Start n8n and access at http://localhost:5678
- [x] Configure n8n data directory (default: `~/.n8n`)

### 1.3 Telegram Bot
- [x] Create bot via @BotFather on Telegram (t.me/MyMinnaBot)
- [x] Save bot token: (stored in n8n Cloud)
- [x] Configure bot commands (/start, /status, /review)
- [x] Chat ID: `5116614789`

### 1.4 Google OAuth Setup
- [x] Create Google Cloud project
- [x] Enable Gmail API
- [x] Enable Google Calendar API
- [x] Create OAuth 2.0 credentials (Desktop app type)
  - Client ID: (stored in n8n Cloud)
  - Client Secret: (stored in n8n Cloud)
- [x] Configure Gmail credentials in n8n (tested successfully)
- [x] ~~Local n8n credential setup~~ (skipped - going direct to n8n Cloud)

### 1.5 Claude MCP Configuration
- [x] Created `.mcp.json` with apple-events and mac-messages servers
- [x] Updated `.claude/settings.local.json` with MCP permissions
- [x] Created ContextCarrie agent for library documentation lookup
- [x] Created `CLAUDE.md` with guidelines for using ContextCarrie

### 1.6 n8n Cloud + Cloudflare Tunnel Setup (NEW ARCHITECTURE)
- [x] Sign up for n8n Cloud (https://minnabot.app.n8n.cloud/)
- [x] Install cloudflared (`brew install cloudflared`) - v2026.1.1
- [x] Authenticate cloudflared with Cloudflare account (cert at ~/.cloudflared/cert.pem)
- [x] **Domain**: johngirard.com (NS pointing to Cloudflare)
- [x] Create Cloudflare Tunnel for MCP server access (ID: `2ef042f3-8a96-40a3-b4d2-d9b1bdfd9043`)
- [x] Configure tunnel to expose local MCP HTTP endpoints (`mcp.johngirard.com` → localhost:8765)
- [x] Test tunnel connectivity (verified working 2026-01-21)

### 1.7 n8n Cloud Credentials
- [x] Configure Telegram Bot credential in n8n Cloud
- [x] Configure Gmail OAuth in n8n Cloud (native n8n OAuth)
- [x] Configure Google Calendar OAuth in n8n Cloud (native n8n OAuth)
- [ ] Add additional Gmail accounts as needed
- [x] Configure Claude/Anthropic API credential
- [x] Configure Header Auth for MCP Bridge (Authorization header)

---

## Phase 2: MCP HTTP Bridge

### 2.1 Create HTTP Wrappers for MCP Servers
MCP servers use stdio, but n8n Cloud needs HTTP endpoints. Create a bridge:
- [x] Create HTTP server that wraps MCP protocol (`mcp-bridge/server.py`)
- [x] Endpoint for apple-events MCP (4 tools: reminders_tasks, reminders_lists, calendar_events, calendar_calendars)
- [x] Endpoint for mac-messages MCP (9 tools including get_recent_messages, send_message, fuzzy_search)
- [x] Test locally before exposing via tunnel (verified working 2026-01-21)

### 2.2 Test Integrations via n8n Cloud
- [ ] Test: Telegram receive message (webhook)
- [ ] Test: Telegram send message
- [ ] Test: Gmail read/send
- [ ] Test: Google Calendar read/write
- [ ] Test: apple-events via HTTP bridge
- [ ] Test: mac-messages via HTTP bridge

---

## Phase 3: Core Workflows

### 3.1 Telegram Message Handler (Workflow #1)
**File**: `n8n-workflows/01-telegram-handler.json`
- [ ] Create workflow with Telegram Trigger
- [ ] Add IF node to filter by chat ID (only allow 5116614789)
- [ ] Add AI Agent node with Claude
- [ ] Configure tool routing (Switch node)
- [ ] Connect Gmail node
- [ ] Connect Google Calendar node
- [ ] Connect MCP clients (apple-events, mac-messages)
- [ ] Add response formatter
- [ ] Add Telegram send response
- [ ] Test end-to-end with simple query
- [ ] Test with tool-calling query

### 3.2 Morning Review (Workflow #2)
**File**: `n8n-workflows/02-morning-review.json`
- [ ] Create workflow with Cron trigger (7:00 AM)
- [ ] Add parallel data fetches
- [ ] Add AI Agent for synthesis
- [ ] Add Telegram send
- [ ] Test manually
- [ ] Enable cron

### 3.3 Evening Review (Workflow #3)
**File**: `n8n-workflows/03-evening-review.json`
- [ ] Create workflow with Cron trigger (8:00 PM)
- [ ] Add data fetches (completed, incomplete, tomorrow)
- [ ] Add AI Agent for planning
- [ ] Add Telegram send
- [ ] Test manually
- [ ] Enable cron

### 3.4 Unanswered Message Monitor (Workflow #4)
**File**: `n8n-workflows/04-unanswered-monitor.json`
- [ ] Create workflow with Cron trigger (every 4 hours, 8AM-10PM)
- [ ] Add mac-messages query
- [ ] Add AI Agent for analysis
- [ ] Add conditional Telegram alert
- [ ] Test manually
- [ ] Enable cron

### 3.5 Weekly Planning (Workflow #5)
**File**: `n8n-workflows/05-weekly-planning.json`
- [ ] Create workflow with Cron trigger (Sunday 7:00 PM)
- [ ] Add comprehensive data fetches
- [ ] Add AI Agent for weekly synthesis
- [ ] Add Telegram send
- [ ] Test manually
- [ ] Enable cron

---

## Phase 4: Planning Rules & Personalization

### 4.1 Document Planning Rules
- [ ] Fill in `docs/planning-rules.md` with actual preferences
- [ ] Time blocking rules
- [ ] Priority classification rules
- [ ] Communication response time rules
- [ ] Weekly review cadence

### 4.2 Configure AI System Prompts
- [ ] Create system prompt that references planning rules
- [ ] Test AI follows rules correctly
- [ ] Iterate on prompt based on results

---

## Phase 5: Testing & Refinement

### 5.1 Integration Testing
- [ ] Test full day cycle (morning → queries → evening)
- [ ] Test proactive notifications
- [ ] Test error handling (API failures, etc.)

### 5.2 Performance & Reliability
- [ ] Monitor n8n execution logs
- [ ] Check for rate limiting issues
- [ ] Verify cron jobs fire reliably

### 5.3 Iterate
- [ ] Adjust prompts based on output quality
- [ ] Tune notification frequency
- [ ] Add/remove tools as needed

---

## Quick Reference

### MCP Server Commands

**apple-events**:
```bash
node /Users/johngirard/projects/fradser/mcp-server-apple-events/bin/run.cjs
```

**mac-messages**:
```bash
mac-messages-mcp
# or: /Users/johngirard/.local/bin/mac-messages-mcp
```

### n8n Commands
```bash
# Start n8n
npx n8n

# Start with tunnel (for webhook testing)
npx n8n --tunnel
```

### Key Paths
- Project: `/Users/johngirard/projects/minna`
- apple-events MCP: `/Users/johngirard/projects/fradser/mcp-server-apple-events`
- mac-messages MCP: `/Users/johngirard/projects/minna/mcp-servers/mac_messages_mcp`
- n8n data: `~/.n8n`

### Documentation
- Architecture: `docs/architecture.md` (to create)
- Planning Rules: `docs/planning-rules.md`
- MCP Servers: `docs/mcp-servers.md`
- Workflows: `docs/workflows.md`

---

## Deployment Target

**Development**: Current MacBook
**Production**: Mac Mini (always-on)

When moving to Mac Mini:
- [ ] Copy project folder
- [ ] Install cloudflared and copy credentials
- [ ] Install MCP servers (mac-messages, apple-events)
- [ ] Grant Full Disk Access for Messages DB
- [ ] Sign into iMessage on Mac Mini
- [ ] Run cloudflared as a service (`brew services start cloudflared`)
- [ ] Verify tunnel connectivity from n8n Cloud

---

## Notes / Blockers

_Add any blockers or notes here as you work through the plan._

- Routine.co integration is on hold (no existing MCP, need API research)
- mac-messages-mcp installed from local clone due to PyPI version having FastMCP API issue

---

## Changelog

### 2026-01-21 (Session 5)
- **n8n Cloud Setup Complete**
  - Instance: https://minnabot.app.n8n.cloud/
  - Configured credentials: Telegram Bot, Gmail (native OAuth), Google Calendar (native OAuth), Anthropic API, Header Auth (MCP Bridge)
- Updated MCP bridge to accept both `X-API-Key` and `Authorization` headers (for n8n Header Auth compatibility)
- Next: Build Telegram Message Handler workflow

### 2026-01-21 (Session 4)
- **Built MCP HTTP Bridge** (`mcp-bridge/`)
  - FastAPI server that wraps MCP stdio protocol as HTTP REST endpoints
  - Persistent MCP connections for performance
  - API key authentication for security
  - Tested successfully: reminders (14 lists), messages (recent messages retrieved)
  - Calendar access needs permissions grant in System Settings
- Created bridge documentation and startup scripts
- **Configured Cloudflare Tunnel**
  - Tunnel ID: `2ef042f3-8a96-40a3-b4d2-d9b1bdfd9043`
  - Public URL: `https://mcp.johngirard.com`
  - Re-authenticated cloudflared for johngirard.com domain
  - Verified end-to-end: tool calls work through tunnel

### 2026-01-21 (Session 3)
- Installed cloudflared (v2026.1.1)
- Authenticated with Cloudflare account
- Created test tunnel (deleted - will recreate during HTTP bridge setup)
- Domain chosen: johngirard.com
- Added deployment checklist for Mac Mini migration
- Removed local n8n credential tasks (going direct to n8n Cloud)

### 2025-01-21 (Session 2)
- Completed MCP server setup (mac-messages verified with 327k messages)
- Installed n8n locally (v2.4.4)
- Created Telegram bot (t.me/MyMinnaBot)
- Set up Google Cloud OAuth (Gmail + Calendar APIs)
- Tested Gmail connection in n8n (successful)
- **Architecture change**: Switching to n8n Cloud + Cloudflare Tunnel
  - Local n8n webhooks don't work for Telegram (needs public URL)
  - n8n Cloud handles webhooks natively
  - Cloudflare Tunnel will expose local MCP servers
- Created ContextCarrie agent for documentation lookup
- Created CLAUDE.md with guidelines

### 2025-01-21 (Session 1)
- Created project structure
- Installed mac_messages_mcp from GitHub (local clone)
- Created planning documents
- Defined 5 core workflows
