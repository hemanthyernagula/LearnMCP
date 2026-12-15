"""Step 5: connect as different users, with a fake token, and with no token."""

import asyncio
import json
from pathlib import Path

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

SERVER_URL = "http://127.0.0.1:8001/mcp"
TOKENS = json.loads(Path(__file__).with_name("tokens.json").read_text())



async def connect(label: str, token: str | None) -> None:
    print(f"\n=== {label} ===")

    # The token travels in an HTTP header, not in the tool arguments.
    headers = {"Authorization": f"Bearer {token}"} if token else {}

    try:
        async with httpx.AsyncClient(headers=headers) as http:
            async with streamable_http_client(SERVER_URL, http_client=http) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()

                    who = await session.call_tool("whoami", {})
                    print("Server says I am:", who.content[0].text)

                    customer = await session.call_tool("get_customer", {"customer_id": 1})
                    print("Customer 1:      ", customer.structuredContent)
    # The SDK wraps errors in a group, so we use except* to look inside it.
    except* httpx.HTTPStatusError as group:
        for error in group.exceptions:
            print("REJECTED:", error)


async def main() -> None:
    await connect("Alice", TOKENS["alice"])
    await connect("Bob", TOKENS["bob"])
    await connect("Charlie", TOKENS["charlie"])
    await connect("Fake token", "i-am-alice-trust-me")
    await connect("No token", None)


asyncio.run(main())
