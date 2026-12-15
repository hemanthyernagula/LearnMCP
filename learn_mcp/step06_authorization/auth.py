"""AUTHENTICATION: who are you? Same code as step 5, moved to its own file."""

import json
from pathlib import Path

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken, TokenVerifier

# Reuse the tokens that you created in step 5.
TOKENS_FILE = Path(__file__).parent.parent / "step05_authentication" / "tokens.json"
USER_BY_TOKEN = {token: user for user, token in json.loads(TOKENS_FILE.read_text()).items()}


class DemoTokenVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        user = USER_BY_TOKEN.get(token)
        if user is None:
            return None
        return AccessToken(token=token, client_id=user, scopes=[])


def current_user() -> str:
    """Return the user that the verified token belongs to."""
    access_token = get_access_token()
    if access_token is None:
        raise PermissionError("Not authenticated")
    return access_token.client_id
