"""Step 2: a real MCP server. Run this in terminal 1 and leave it running."""

from mcp.server.fastmcp import FastMCP

CUSTOMERS = {1: {"name": "Avery Stone", "company": "Northwind Retail"}}

mcp = FastMCP("Customer Integration Server", host="127.0.0.1", port=8001)


@mcp.tool()
def get_customer(customer_id: int) -> dict:
    """Look up one customer by ID."""
    return CUSTOMERS[customer_id]

@mcp.tool()
def count_customers() -> int:
    """Count all customers."""
    return len(CUSTOMERS)

@mcp.tool()
def list_customer_ids() -> int:
    """
        Lists down all available customer ids
    """
    return list(CUSTOMERS.keys())

if __name__ == "__main__":
    # Starts a web server. Clients connect to http://127.0.0.1:8001/mcp
    mcp.run(transport="streamable-http")
