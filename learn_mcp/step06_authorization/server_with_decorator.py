"""Step 6b: the same server, with the permission check written as a decorator.

Run this INSTEAD of server.py. The client does not change at all.
"""

from typing import Any

from auth import DemoTokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from permissions import requires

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


# Order matters. Python applies decorators from the bottom up:
# first @requires wraps the function, then @mcp.tool() registers that wrapper.
# If you swap them, the SDK registers the function WITHOUT the check.
# check_every_tool_is_protected() below catches that mistake at startup.
@mcp.tool()
@requires("customer:read")
def get_customer(customer_id: int) -> dict[str, Any]:
    """Look up one customer by ID."""
    if customer_id not in CUSTOMERS:
        raise ValueError(f"Customer {customer_id} not found")
    return CUSTOMERS[customer_id]


@mcp.tool()
@requires("customer:update")
def update_customer(customer_id: int, name: str, email: str) -> dict[str, Any]:
    """Change the name and email of one customer."""
    if customer_id not in CUSTOMERS:
        raise ValueError(f"Customer {customer_id} not found")
    CUSTOMERS[customer_id] = {"name": name, "email": email}
    return CUSTOMERS[customer_id]


def check_every_tool_is_protected() -> None:
    """Safety net: refuse to start if any tool has no @requires."""
    for tool in mcp._tool_manager.list_tools():
        if not hasattr(tool.fn, "required_permission"):
            raise RuntimeError(f"Tool '{tool.name}' has no @requires(...) check")


if __name__ == "__main__":
    check_every_tool_is_protected()
    mcp.run(transport="streamable-http")
