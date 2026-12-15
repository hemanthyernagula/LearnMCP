"""Step 5: the server now asks "who are you?" before it answers anything."""

import json
from pathlib import Path
from typing import Any

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP

CUSTOMERS = {
    1: {"name": "Avery Stone", "company": "Northwind Retail"},
    2: {"name": "Maya Chen", "company": "Bluebird Logistics"},
}

# tokens.json maps user -> token. The server needs the reverse: token -> user.
TOKENS_FILE = Path(__file__).with_name("tokens.json")
USER_BY_TOKEN = {token: user for user, token in json.loads(TOKENS_FILE.read_text()).items()}


class DemoTokenVerifier(TokenVerifier):
    """The SDK calls this for every HTTP request that carries a token."""

    async def verify_token(self, token: str) -> AccessToken | None:
        user = USER_BY_TOKEN.get(token)
        if user is None:
            return None  # unknown token: the SDK answers 401
        return AccessToken(token=token, client_id=user, scopes=[])


mcp = FastMCP(
    "Customer Integration Server",
    host="127.0.0.1",
    port=8001,
    token_verifier=DemoTokenVerifier(),
    # The SDK requires these two URLs. In production, issuer_url is the login
    # system that hands out tokens. This demo has none, so it is a placeholder.
    auth=AuthSettings(
        issuer_url="http://127.0.0.1:8001",
        resource_server_url="http://127.0.0.1:8001/mcp",
    ),
)


def current_user() -> str:
    """Return the user that the verified token belongs to."""
    access_token = get_access_token()
    if access_token is None:
        raise PermissionError("Not authenticated")
    return access_token.client_id


@mcp.tool()
def whoami() -> str:
    """Return the name of the authenticated user."""
    return current_user()


@mcp.tool()
def get_customer(customer_id: int) -> dict[str, Any]:
    """Look up one customer by ID."""
    print(f">>> get_customer called by {current_user()}", flush=True)
    if customer_id not in CUSTOMERS:
        raise ValueError(f"Customer {customer_id} not found")
    return CUSTOMERS[customer_id]


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
