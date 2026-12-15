"""Step 2: a real MCP client. Run this in terminal 2 while the server is running.

Notice that this file never imports server.py. All it knows is a URL.
"""

import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

SERVER_URL = "http://127.0.0.1:8001/mcp"



async def main() -> None:
    # 1. Transport: the pipe that carries messages to and from the server.
    async with streamable_http_client(SERVER_URL) as (read, write, _):
        # 2. Session: speaks the MCP protocol over that pipe.
        async with ClientSession(read, write) as session:
            # 3. Handshake: both sides introduce themselves.
            info = await session.initialize()
            print("Connected to:    ", info.serverInfo.name)
            print("Protocol version:", info.protocolVersion)

            # 4. Discovery: ask the server which tools it has.
            response = await session.list_tools()
            for tool in response.tools:
                print("\nTool found: ", tool.name)
                print("Description:", tool.description)
                print("Input:      ", tool.inputSchema)


asyncio.run(main())
