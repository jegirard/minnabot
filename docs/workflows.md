# n8n Workflow Specifications

## Overview

All workflows follow Option A architecture: n8n as orchestrator, Claude API for reasoning, native nodes + MCP for tool execution.

---

## Core Workflows

### 1. Telegram Message Handler
**Trigger**: Telegram Trigger (on message)
**Purpose**: Handle all user-initiated requests

```
[Telegram Trigger]
    │
    ▼
[AI Agent Node - Claude]
    │ ← reasoning + tool selection
    ▼
[Tool Router (Switch)]
    ├── Gmail tools → [Gmail Node]
    ├── Calendar tools → [Google Calendar Node]
    ├── Reminders/EventKit → [MCP Client: apple-events]
    ├── Messages query → [MCP Client: mac-messages]
    └── No tool needed → (direct response)
    │
    ▼
[Response Formatter]
    │
    ▼
[Telegram Send Message]
```

**AI Agent System Prompt**:
```
You are Minna, a personal assistant. You help with:
- Querying and managing reminders (Apple Reminders)
- Querying and managing calendar events (Apple Calendar + Google Calendar)
- Searching and reading messages (iMessage)
- Managing emails (Gmail)
- Answering questions based on the above data sources

Reference the planning rules at docs/planning-rules.md when making scheduling decisions.

Available tools: [list dynamically populated]
```

---

### 2. Morning Review
**Trigger**: Cron (e.g., 7:00 AM daily)
**Purpose**: Proactive morning briefing

```
[Cron Trigger: 7:00 AM]
    │
    ▼
[Parallel Data Fetch]
    ├── [Google Calendar: Today's events]
    ├── [MCP apple-events: Today's reminders]
    ├── [MCP apple-events: Overdue reminders]
    ├── [Gmail: Unread important emails]
    └── [MCP mac-messages: Unread messages]
    │
    ▼
[AI Agent Node - Claude]
    │ ← synthesize into briefing
    │ ← apply planning rules
    ▼
[Telegram Send Message]
```

**Output Format**:
```
Good morning! Here's your day:

📅 CALENDAR (3 events)
• 9:00 - Team standup
• 14:00 - 1:1 with Sarah
• 16:00 - Dentist

✅ REMINDERS DUE TODAY (2)
• Submit expense report (Work)
• Call mom (Personal)

⚠️ OVERDUE (1)
• Review PR #123 (2 days overdue)

📧 UNREAD EMAILS (5)
• 2 from Boss (flagged important)
• 3 others

💬 UNREAD MESSAGES (3)
• Amber (2 messages)
• Mom (1 message)

🎯 SUGGESTED FOCUS: [AI-generated based on priorities]
```

---

### 3. Evening Review
**Trigger**: Cron (e.g., 8:00 PM daily)
**Purpose**: Day summary and next-day planning

```
[Cron Trigger: 8:00 PM]
    │
    ▼
[Parallel Data Fetch]
    ├── [MCP apple-events: Completed today]
    ├── [MCP apple-events: Incomplete from today]
    ├── [Google Calendar: Tomorrow's events]
    └── [MCP apple-events: Tomorrow's reminders]
    │
    ▼
[AI Agent Node - Claude]
    │ ← summarize day
    │ ← plan tomorrow
    │ ← apply planning rules
    ▼
[Telegram Send Message]
```

---

### 4. Unanswered Message Monitor
**Trigger**: Cron (every 4 hours during waking hours)
**Purpose**: Flag messages needing response

```
[Cron Trigger: Every 4 hours, 8AM-10PM]
    │
    ▼
[MCP mac-messages: Get conversations]
    │
    ▼
[AI Agent Node - Claude]
    │ ← identify unanswered threads
    │ ← check against response time rules
    │ ← filter noise (group chats, marketing, etc.)
    ▼
[IF unanswered > threshold]
    │
    ▼
[Telegram Send Message]
```

---

### 5. Weekly Planning
**Trigger**: Cron (Sunday evening or Monday morning)
**Purpose**: Weekly review and planning

```
[Cron Trigger: Sunday 7:00 PM]
    │
    ▼
[Parallel Data Fetch]
    ├── [MCP apple-events: Past week completed]
    ├── [MCP apple-events: Past week incomplete]
    ├── [Google Calendar: Next week events]
    ├── [MCP apple-events: All active reminders]
    └── [Historical: Task completion rate]
    │
    ▼
[AI Agent Node - Claude]
    │ ← generate weekly summary
    │ ← suggest priorities for next week
    │ ← identify patterns/analytics
    │ ← apply planning rules
    ▼
[Telegram Send Message]
```

---

## Supporting Workflows

### 6. Send Message Helper
**Trigger**: Called by other workflows
**Purpose**: Unified message sending with confirmation

```
[Workflow Trigger: params(service, recipient, message)]
    │
    ▼
[Switch: service]
    ├── iMessage → [MCP mac-messages: send]
    ├── Email → [Gmail: send]
    └── Telegram → [Telegram: send]
    │
    ▼
[Return: success/failure]
```

### 7. Draft Response Helper
**Trigger**: User request via Telegram
**Purpose**: AI-assisted response drafting

```
[Input: conversation context + instructions]
    │
    ▼
[AI Agent Node - Claude]
    │ ← draft response
    │ ← match tone/style
    ▼
[Telegram: Send draft for approval]
    │
    ▼
[Wait for user: approve/edit/reject]
    │
    ▼
[IF approved: Send Message Helper]
```

---

## Workflow File Naming Convention

```
n8n-workflows/
├── 01-telegram-handler.json
├── 02-morning-review.json
├── 03-evening-review.json
├── 04-unanswered-monitor.json
├── 05-weekly-planning.json
├── helpers/
│   ├── send-message.json
│   └── draft-response.json
└── templates/
    └── mcp-client-setup.json
```

---

## Environment Variables / Credentials Needed

| Credential | n8n Credential Type | Notes |
|------------|---------------------|-------|
| Telegram Bot | Telegram API | Get from @BotFather |
| Google OAuth | Google OAuth2 API | Gmail + Calendar scopes |
| Claude API | HTTP Header Auth | Anthropic API key |
| MCP Servers | (configured in nodes) | Local paths |

---

## Next Steps

1. [ ] Set up n8n locally
2. [ ] Create Telegram bot
3. [ ] Configure Google OAuth credentials
4. [ ] Install mac_messages_mcp
5. [ ] Build workflow #1 (Telegram handler)
6. [ ] Test with simple queries
7. [ ] Build remaining workflows
