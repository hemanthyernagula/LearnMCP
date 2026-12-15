"""Step 4: talk to the MCP server WITHOUT the MCP SDK.

Only plain HTTP and JSON, so you can see every message that the SDK was
sending for you. Uses the step 3 server.
"""

import json
from typing import Any

import httpx

SERVER_URL = "http://127.0.0.1:8001/mcp"

# The server may answer with plain JSON or with an event stream (SSE).
# The protocol requires the client to say that it accepts both.
headers = {"Accept": "application/json, text/event-stream"}


def send(http: httpx.Client, title: str, message: dict[str, Any]) -> httpx.Response:
    print(f"\n===== {title} =====")
    print("CLIENT SENDS:")
    print(json.dumps(message, indent=2))

    response = http.post(SERVER_URL, json=message, headers=headers)

    print(f"SERVER REPLIES: HTTP {response.status_code}")
    # In an event stream, the JSON is on the line that starts with "data: ".
    for line in response.text.splitlines():
        if line.startswith("data: {"):
            print(json.dumps(json.loads(line.removeprefix("data: ")), indent=2))
    return response


with httpx.Client() as http:
    # Message 1: the handshake. This is session.initialize().
    response = send(http, "1. initialize", {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {"name": "raw-client", "version": "1.0"},
        },
    })

    # The server gives us a session ID. We must send it with every later message.
    headers["Mcp-Session-Id"] = response.headers["mcp-session-id"]
    headers["MCP-Protocol-Version"] = "2025-11-25"
    print("Session ID:", headers["Mcp-Session-Id"])

    # Message 2: "I am ready". It has no "id", so no answer is expected.
    send(http, "2. initialized", {
        "jsonrpc": "2.0",
        "method": "notifications/initialized",
    })

    # Message 3: discovery. This is session.list_tools().
    send(http, "3. tools/list", {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
    })

    # Message 4: the tool call. This is session.call_tool().
    send(http, "4. tools/call", {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "get_customer", "arguments": {"customer_id": 1}},
    })

    # Finally, tell the server that we are done with this session.
    http.delete(SERVER_URL, headers=headers)
