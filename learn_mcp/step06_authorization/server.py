"""Step 6: every tool checks a permission before it does anything else."""

from typing import Any

from auth import DemoTokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from permissions import require_permission

CUSTOMERS = {
    1: {"name": "Avery Stone", "email": "avery@example.test"},
    2: {"name": "Maya Chen", "email": "maya@example.test"},
}

mcp = FastMCP(
    "Customer Integration Server",
    host="127.0.0.1",
    port=8001,
    token_verifier=DemoTokenVerifier(),
    auth=AuthSettings(
        issuer_url="http://127.0.0.1:8001",
        resource_server_url="http://127.0.0.1:8001/mcp",
    ),
)


@mcp.tool()
def get_customer(customer_id: int) -> dict[str, Any]:
    """Look up one customer by ID."""
    require_permission("customer:read")
    if customer_id not in CUSTOMERS:
        raise ValueError(f"Customer {customer_id} not found")
    return CUSTOMERS[customer_id]


@mcp.tool()
def update_customer(customer_id: int, name: str, email: str) -> dict[str, Any]:
    """Change the name and email of one customer."""
    require_permission("customer:update")
    if customer_id not in CUSTOMERS:
        raise ValueError(f"Customer {customer_id} not found")
    CUSTOMERS[customer_id] = {"name": name, "email": email}
    return CUSTOMERS[customer_id]


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
