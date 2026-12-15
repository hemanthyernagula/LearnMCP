"""Step 5: create one random token per user. Run this once.

The tokens go into tokens.json, so that no secret is written in source code.
"""

import json
import secrets
from pathlib import Path

TOKENS_FILE = Path(__file__).with_name("tokens.json")

tokens = {user: secrets.token_urlsafe(24) for user in ["alice", "bob", "charlie"]}
TOKENS_FILE.write_text(json.dumps(tokens, indent=2))
print("Created", TOKENS_FILE)
