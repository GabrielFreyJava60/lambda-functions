from fastapi import HTTPException, Header, Depends
from typing import Annotated
from collections import defaultdict

# API Keys database
# Format: {api_key: {"username": str, "role": str}}
API_KEYS = {
    "user1-api-key-12345": {"username": "user1", "role": "user"},
    "user2-api-key-67890": {"username": "user2", "role": "user"},
    "admin-api-key-admin": {"username": "admin", "role": "admin"},
}

# Statistics tracker: {username: request_count}
user_statistics: dict[str, int] = defaultdict(int)


def get_current_user(x_api_key: Annotated[str, Header()]) -> dict:
    """
    Validate API key and return user info.
    """
    if x_api_key not in API_KEYS:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )
    return API_KEYS[x_api_key]


def require_role(allowed_roles: list[str]):
    """Factory function to create a dependency that checks for specific roles and tracks requests."""
    def role_checker(user: Annotated[dict, Depends(get_current_user)]) -> dict:
        if user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. Required role: {allowed_roles}"
            )
        user_statistics[user["username"]] += 1
        return user
    return role_checker


require_user = require_role(["user", "admin"])
require_admin = require_role(["admin"])


def get_statistics() -> dict[str, int]:
    """
    Get request statistics for all users.
    """
    return dict(user_statistics)

