"""AUTHORIZATION: what are you allowed to do?

This table exists only on the server. A client can neither see nor change it.
"""

import functools

from auth import current_user

PERMISSIONS = {
    "alice": {"customer:read", "customer:update"},
    "bob": {"customer:read"},
    "charlie": set(),
}



def require_permission(permission: str) -> None:
    """Stop the tool if the authenticated user does not have this permission."""
    user = current_user()

    # An unknown user gets an empty set, so the default answer is "no".
    allowed = permission in PERMISSIONS.get(user, set())

    print(f">>> {user} needs {permission}: {'ALLOWED' if allowed else 'DENIED'}", flush=True)
    if not allowed:
        raise PermissionError(f"Access denied: {user} does not have {permission}")


def requires(permission: str):
    """Decorator version: @requires("customer:read") runs the check for you."""

    def decorator(tool_function):
        # functools.wraps copies the name, docstring and signature of the
        # original function. Without it, the SDK could not build the right
        # input schema, and clients would see a broken tool.
        @functools.wraps(tool_function)
        def wrapper(*args, **kwargs):
            require_permission(permission)
            return tool_function(*args, **kwargs)

        wrapper.required_permission = permission  # lets us inspect it later
        return wrapper

    return decorator
