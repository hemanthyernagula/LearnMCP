"""Step 1b: the same function, registered as an MCP tool.

No client and no network yet. We only print what the server WOULD tell a
client about its tools.
"""

import asyncio

from mcp.server.fastmcp import FastMCP

CUSTOMERS = {1: {"name": "Avery Stone", "company": "Northwind Retail"}}

mcp = FastMCP("Customer Integration Server")


# The decorator registers the function as a tool. The SDK builds the schema
# from the function name, the docstring and the type hints.
@mcp.tool()
def get_customer(customer_id: int) -> dict:
    """Look up one customer by ID."""
    return CUSTOMERS[customer_id]


async def show_tools() -> None:
    for tool in await mcp.list_tools():
        print("name:       ", tool.name)
        print("description:", tool.description)
        print("inputSchema:", tool.inputSchema)


asyncio.run(show_tools())
