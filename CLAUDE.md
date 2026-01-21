# Claude Code Guidelines for Minna

## Using ContextCarrie for External System Documentation

**IMPORTANT**: When you need information about external systems, libraries, or APIs (n8n, Telegram Bot API, Cloudflare, etc.), invoke the **ContextCarrie** agent to fetch accurate, up-to-date documentation via Context7.

### When to Use ContextCarrie

- Looking up n8n node configurations or APIs
- Understanding Telegram Bot API methods
- Checking Cloudflare Tunnel setup
- Any library/framework documentation needs

### How to Invoke

```
@context-carrie How do I configure the Telegram Trigger node in n8n?
```

Or use the agent directly - ContextCarrie will:
1. Resolve the library ID via `mcp__context7__resolve-library-id`
2. Fetch documentation via `mcp__context7__get-library-docs`
3. Provide accurate, current information

### Anti-Patterns

- **DON'T** guess API signatures from training data
- **DON'T** assume you know the current API
- **DO** always fetch docs via ContextCarrie/Context7 for external systems

## Project-Specific Agents

| Agent | Purpose |
|-------|---------|
| ContextCarrie | Library/API documentation lookup via Context7 |

## Key Credentials (Reference Only)

These are stored securely but referenced here for context:

- **Telegram Bot**: t.me/MyMinnaBot
- **Google OAuth**: Configured for Gmail + Calendar APIs
- **MCP Servers**: apple-events, mac-messages (local, exposed via Cloudflare Tunnel)

## Architecture

See `PLANNING.md` for current architecture:
- **n8n Cloud** for workflow orchestration
- **Cloudflare Tunnel** to expose local MCP servers
- **Native n8n nodes** for Gmail, Calendar, Telegram
