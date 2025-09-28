from fastapi import Header, HTTPException
from typing import Optional

async def get_bearer_token(authorization: Optional[str] = Header(None)) -> Optional[str]:
    if not authorization:
        return None
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=400, detail="Invalid auth header")
    return authorization.split(" ", 1)[1]

async def get_current_email(token: Optional[str] = None) -> Optional[str]:
    # TODO: validate Microsoft token; placeholder extracts dummy email from token for dev
    if not token:
        return None
    if token == "admin-token":
        return "admin@example.com"
    if token == "user-token":
        return "user@example.com"
    return None