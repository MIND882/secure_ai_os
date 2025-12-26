import jwt
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

DJANGO_SECRET_KEY = "django-insecure-&!%4otymu(+i@@vv%@dz=ml4d&(vvhe^6h(qk1#n59j8%fvyg4"
ALGORITHM = "HS256"


def _decode_jwt_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            DJANGO_SECRET_KEY,
            algorithms=[ALGORITHM],
            options={
                "verify_aud": False,
                "verify_iss": False,
            },
            leeway=10,
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="JWT expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid JWT")

    if payload.get("token_type") != "access":
        raise HTTPException(status_code=403, detail="Invalid token type")

    if "user_id" not in payload:
        raise HTTPException(status_code=403, detail="Invalid auth payload")

    return {
        "principal_type": "user",
        "user_id": int(payload["user_id"]),
    }


def verify_jwt(credentials: HTTPAuthorizationCredentials):
    return _decode_jwt_token(credentials.credentials)
