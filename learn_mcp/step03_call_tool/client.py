"""Step 3: call a tool and read the result."""

import asyncio
from typing import Any

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

SERVER_URL = "http://127.0.0.1:8001/mcp"


async def call(session: ClientSession, arguments: dict[str, Any]) -> None:
    print(f"\nCalling get_customer with {arguments}")

    # The client sends a tool NAME and ARGUMENTS. The server runs the function.
    result = await session.call_tool("get_customer", arguments)

    print("isError:          ", result.isError)
    print("content:          ", result.content[0].text)
    print("structuredContent:", result.structuredContent)



async def main() -> None:
    async with streamable_http_client(SERVER_URL) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            await call(session, {"customer_id": 1})  # works
            await call(session, {"customer_id": 99})  # no such customer
            await call(session, {"customer_id": "abc"})  # wrong type


asyncio.run(main())
