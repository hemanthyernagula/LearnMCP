"""Step 6: every user tries everything. The server decides what is allowed.

Notice that this file contains no permission rules at all.
"""

import asyncio
import json
from pathlib import Path
from typing import Any

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

SERVER_URL = "http://127.0.0.1:8001/mcp"
TOKENS_FILE = Path(__file__).parent.parent / "step05_authentication" / "tokens.json"
TOKENS = json.loads(TOKENS_FILE.read_text())


async def call(session: ClientSession, tool: str, arguments: dict[str, Any]) -> None:
    result = await session.call_tool(tool, arguments)
    if result.isError:
        print(f"{tool}: FAILED  ", result.content[0].text)
    else:
        print(f"{tool}: OK      ", result.structuredContent)


async def run_as(user: str) -> None:
    print(f"\n=== {user} ===")
    headers = {"Authorization": f"Bearer {TOKENS[user]}"}
    async with httpx.AsyncClient(headers=headers) as http:
        async with streamable_http_client(SERVER_URL, http_client=http) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()

                tools = await session.list_tools()
                print("Can see:", [tool.name for tool in tools.tools])

                await call(session, "get_customer", {"customer_id": 99})
                await call(session, "update_customer", {
                    "customer_id": 1,
                    "name": f"Changed by {user}",
                    "email": "changed@example.test",
                })


async def main() -> None:
    for user in ["alice", "bob", "charlie"]:
        await run_as(user)


asyncio.run(main())
