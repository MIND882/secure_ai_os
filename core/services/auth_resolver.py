from fastapi import Header, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from core.services.jwt_validator import verify_jwt
from core.services.api_key_validator import verify_api_key

bearer_scheme = HTTPBearer(auto_error=False)


def resolve_auth(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    x_api_key: str = Header(None, alias="X-API-Key"),
):
    """
    Decide auth method:
    - JWT (human) has priority
    - API Key (service) fallback
    """

    if credentials is not None:
        return verify_jwt(credentials)

    if x_api_key:
        return verify_api_key(x_api_key)

    raise HTTPException(
        status_code=401,
        detail="Authentication required",
    )
