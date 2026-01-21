#!/usr/bin/env python3
"""
MCP HTTP Bridge Server

Exposes MCP servers (stdio-based) as HTTP endpoints for n8n Cloud integration.
Manages persistent MCP server processes and translates HTTP requests to JSON-RPC.
"""

import asyncio
import json
import logging
import os
import sys
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("mcp-bridge")

# Configuration
API_KEY = os.environ.get("MCP_BRIDGE_API_KEY", "change-me-in-production")
MCP_SERVERS = {
    "apple-events": {
        "command": "node",
        "args": ["/Users/johngirard/projects/fradser/mcp-server-apple-events/bin/run.cjs"],
    },
    "mac-messages": {
        "command": "/Users/johngirard/.local/bin/mac-messages-mcp",
        "args": [],
    },
}


class MCPClient:
    """Manages a single MCP server process and communication."""

    def __init__(self, name: str, command: str, args: list[str]):
        self.name = name
        self.command = command
        self.args = args
        self.process: asyncio.subprocess.Process | None = None
        self.request_id = 0
        self.pending_requests: dict[int, asyncio.Future] = {}
        self.tools: list[dict] = []
        self.initialized = False
        self._read_task: asyncio.Task | None = None
        self._lock = asyncio.Lock()

    async def start(self) -> None:
        """Start the MCP server process."""
        logger.info(f"Starting MCP server: {self.name}")

        self.process = await asyncio.create_subprocess_exec(
            self.command,
            *self.args,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        # Start reading responses
        self._read_task = asyncio.create_task(self._read_responses())

        # Initialize the MCP connection
        await self._initialize()

        # Get available tools
        await self._list_tools()

        logger.info(f"MCP server {self.name} ready with {len(self.tools)} tools")

    async def stop(self) -> None:
        """Stop the MCP server process."""
        if self._read_task:
            self._read_task.cancel()
            try:
                await self._read_task
            except asyncio.CancelledError:
                pass

        if self.process:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), timeout=5.0)
            except asyncio.TimeoutError:
                self.process.kill()
            self.process = None

        self.initialized = False
        logger.info(f"MCP server {self.name} stopped")

    async def _send_request(self, method: str, params: dict | None = None) -> Any:
        """Send a JSON-RPC request and wait for response."""
        if not self.process or not self.process.stdin:
            raise RuntimeError(f"MCP server {self.name} not running")

        async with self._lock:
            self.request_id += 1
            request_id = self.request_id

        request = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method,
        }
        if params:
            request["params"] = params

        # Create future for response
        future: asyncio.Future = asyncio.get_event_loop().create_future()
        self.pending_requests[request_id] = future

        # Send request
        message = json.dumps(request) + "\n"
        self.process.stdin.write(message.encode())
        await self.process.stdin.drain()

        logger.debug(f"[{self.name}] Sent: {method} (id={request_id})")

        # Wait for response with timeout
        try:
            response = await asyncio.wait_for(future, timeout=30.0)
            return response
        except asyncio.TimeoutError:
            self.pending_requests.pop(request_id, None)
            raise RuntimeError(f"Timeout waiting for response to {method}")

    async def _read_responses(self) -> None:
        """Read responses from the MCP server."""
        if not self.process or not self.process.stdout:
            return

        buffer = ""
        while True:
            try:
                chunk = await self.process.stdout.read(4096)
                if not chunk:
                    logger.warning(f"[{self.name}] EOF from server")
                    break

                buffer += chunk.decode()

                # Process complete JSON messages (newline-delimited)
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    line = line.strip()
                    if not line:
                        continue

                    try:
                        message = json.loads(line)
                        await self._handle_message(message)
                    except json.JSONDecodeError as e:
                        logger.error(f"[{self.name}] Invalid JSON: {e}")

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"[{self.name}] Read error: {e}")
                break

    async def _handle_message(self, message: dict) -> None:
        """Handle an incoming message from the MCP server."""
        # Handle JSON-RPC response
        if "id" in message and message["id"] in self.pending_requests:
            request_id = message["id"]
            future = self.pending_requests.pop(request_id)

            if "error" in message:
                future.set_exception(
                    RuntimeError(f"MCP error: {message['error']}")
                )
            else:
                future.set_result(message.get("result"))

            logger.debug(f"[{self.name}] Response for id={request_id}")

        # Handle notifications (no id)
        elif "method" in message and "id" not in message:
            logger.debug(f"[{self.name}] Notification: {message['method']}")

    async def _initialize(self) -> None:
        """Initialize the MCP connection."""
        result = await self._send_request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "mcp-http-bridge",
                "version": "1.0.0"
            }
        })

        # Send initialized notification
        if self.process and self.process.stdin:
            notification = json.dumps({
                "jsonrpc": "2.0",
                "method": "notifications/initialized"
            }) + "\n"
            self.process.stdin.write(notification.encode())
            await self.process.stdin.drain()

        self.initialized = True
        logger.info(f"[{self.name}] Initialized: {result}")

    async def _list_tools(self) -> None:
        """Get the list of available tools."""
        result = await self._send_request("tools/list")
        self.tools = result.get("tools", [])

    async def call_tool(self, tool_name: str, arguments: dict) -> Any:
        """Call a tool on the MCP server."""
        if not self.initialized:
            raise RuntimeError(f"MCP server {self.name} not initialized")

        result = await self._send_request("tools/call", {
            "name": tool_name,
            "arguments": arguments
        })

        return result


class MCPManager:
    """Manages all MCP server connections."""

    def __init__(self):
        self.clients: dict[str, MCPClient] = {}

    async def start_all(self) -> None:
        """Start all configured MCP servers."""
        for name, config in MCP_SERVERS.items():
            client = MCPClient(name, config["command"], config["args"])
            try:
                await client.start()
                self.clients[name] = client
            except Exception as e:
                logger.error(f"Failed to start {name}: {e}")

    async def stop_all(self) -> None:
        """Stop all MCP servers."""
        for client in self.clients.values():
            await client.stop()
        self.clients.clear()

    def get_client(self, name: str) -> MCPClient:
        """Get an MCP client by name."""
        if name not in self.clients:
            raise KeyError(f"Unknown MCP server: {name}")
        return self.clients[name]


# Global manager
manager = MCPManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage MCP server lifecycle."""
    await manager.start_all()
    yield
    await manager.stop_all()


# FastAPI app
app = FastAPI(
    title="MCP HTTP Bridge",
    description="HTTP bridge for MCP servers",
    version="1.0.0",
    lifespan=lifespan,
)


# Authentication dependency
async def verify_api_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
    authorization: str | None = Header(default=None),
):
    """Accept API key via X-API-Key header or Authorization header (for n8n Header Auth)."""
    api_key = x_api_key or authorization
    if not api_key or api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key


# Request/Response models
class ToolCallRequest(BaseModel):
    arguments: dict = {}


class ToolCallResponse(BaseModel):
    success: bool
    result: Any = None
    error: str | None = None


# Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    servers = {
        name: client.initialized
        for name, client in manager.clients.items()
    }
    return {"status": "ok", "servers": servers}


@app.get("/servers")
async def list_servers(api_key: str = Depends(verify_api_key)):
    """List available MCP servers."""
    return {
        name: {
            "initialized": client.initialized,
            "tool_count": len(client.tools)
        }
        for name, client in manager.clients.items()
    }


@app.get("/{server}/tools")
async def list_tools(server: str, api_key: str = Depends(verify_api_key)):
    """List available tools for an MCP server."""
    try:
        client = manager.get_client(server)
        return {"tools": client.tools}
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/{server}/tools/{tool_name}")
async def call_tool(
    server: str,
    tool_name: str,
    request: ToolCallRequest,
    api_key: str = Depends(verify_api_key)
) -> ToolCallResponse:
    """Call a tool on an MCP server."""
    try:
        client = manager.get_client(server)
        result = await client.call_tool(tool_name, request.arguments)
        return ToolCallResponse(success=True, result=result)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Tool call error: {e}")
        return ToolCallResponse(success=False, error=str(e))


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("MCP_BRIDGE_PORT", "8765"))
    uvicorn.run(app, host="0.0.0.0", port=port)
