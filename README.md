# Minna - Personal Assistant

A personal assistant powered by n8n Cloud, Claude, and local MCP servers exposed via Cloudflare Tunnel. Interface via Telegram.

## Architecture

```
┌─────────────┐     ┌─────────────────────────────────────────────────┐
│  Telegram   │◄───►│              n8n Cloud                          │
│  (Interface)│     │  ┌─────────────┐  ┌─────────────────────────┐  │
└─────────────┘     │  │ Cron/Trigger│  │     AI Agent Node       │  │
                    │  │   Nodes     │  │  (Claude for reasoning) │  │
                    │  └─────────────┘  └───────────┬─────────────┘  │
                    │                               │                 │
                    │  ┌────────────────────────────┼────────────────┐│
                    │  │              Tool Layer    │                ││
                    │  │  ┌─────────┐ ┌─────────┐ ┌─┴───────┐       ││
                    │  │  │  Gmail  │ │  GCal   │ │   MCP   │       ││
                    │  │  │ (native)│ │(native) │ │ Client  │       ││
                    │  │  └─────────┘ └─────────┘ └────┬────┘       ││
                    │  └───────────────────────────────┼─────────────┘│
                    └──────────────────────────────────┼──────────────┘
                                                       │
                                            Cloudflare Tunnel
                                                       │
                    ┌──────────────────────────────────┼──────────────┐
                    │      Local MCP Servers (Mac)     │              │
                    │  ┌─────────────┐  ┌─────────────┴───────────┐  │
                    │  │ apple-events│  │    mac_messages_mcp     │  │
                    │  │ (EventKit)  │  │      (iMessage)         │  │
                    │  └─────────────┘  └─────────────────────────┘  │
                    └─────────────────────────────────────────────────┘
```

## Core Capabilities

### Reactive (User-initiated via Telegram)
- Answer questions ("What did Amber say about the cats yesterday?")
- Draft responses to emails/messages
- Ad-hoc task/reminder management

### Proactive (Cron/Trigger-initiated)
- Morning: Review day plan, surface priorities
- Evening: Review completed tasks, plan next day
- Continuous: Flag unanswered messages, triage reminders
- Weekly: Apply planning rules, generate analytics

## Integrations

| Integration | Method | Status |
|-------------|--------|--------|
| Apple Reminders | MCP (apple-events) via Cloudflare Tunnel | Ready (local) |
| Apple Calendar | MCP (apple-events) via Cloudflare Tunnel | Ready (local) |
| iMessage | MCP (mac_messages_mcp) via Cloudflare Tunnel | Ready (327k messages verified) |
| Gmail | n8n Cloud native node | Tested locally, migrate to Cloud |
| Google Calendar | n8n Cloud native node | OAuth ready, to configure |
| Telegram | n8n Cloud native node | Bot created (t.me/MyMinnaBot) |
| Routine.co | TBD | On hold |

## Project Structure

```
minna/
├── README.md              # This file
├── docs/
│   ├── architecture.md    # Detailed architecture
│   ├── planning-rules.md  # Personal planning rules
│   ├── mcp-servers.md     # MCP server inventory
│   └── workflows.md       # n8n workflow specs
├── mcp-servers/           # Custom/extended MCP servers
├── n8n-workflows/         # Exported workflow JSON
├── config/                # Configuration files
└── scripts/               # Utility scripts
```

## Quick Start

1. Sign up for n8n Cloud
2. Install and configure Cloudflare Tunnel (`cloudflared`)
3. Start local MCP HTTP bridge
4. Configure credentials in n8n Cloud (Telegram, Gmail, Calendar)
5. Import/create workflows

See `PLANNING.md` for detailed setup steps.

## Related Projects

- [mcp-server-apple-events](../fradser/mcp-server-apple-events) - Extended EventKit MCP server
