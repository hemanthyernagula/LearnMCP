"""Step 3: same server as step 2, with a print so you can see the tool run."""

from typing import Any

from mcp.server.fastmcp import FastMCP


CUSTOMERS = {
    1: {"name": "Avery Stone", "company": "Northwind Retail"},
    2: {"name": "Maya Chen", "company": "Bluebird Logistics"},
}

mcp = FastMCP("Customer Integration Server", host="127.0.0.1", port=8001)


@mcp.tool()
def get_customer(customer_id: int) -> dict[str, Any]:
    """Look up one customer by ID."""
    print(f">>> get_customer is running, customer_id={customer_id}", flush=True)
    if customer_id not in CUSTOMERS:
        raise ValueError(f"Customer {customer_id} not found")
    return CUSTOMERS[customer_id]


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
