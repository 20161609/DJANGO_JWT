from __future__ import annotations

import os
from datetime import datetime, timedelta
from typing import Any, Dict

from django.conf import settings
from jose import ExpiredSignatureError, JWTError, jwt

JWT_KEY = os.getenv("JWT_KEY", "dev_secret_key_change_me_123456!")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_DAYS = 7

ACCESS_COOKIE_NAME = "access_token"
REFRESH_COOKIE_NAME = "refresh_token"

COOKIE_SECURE = getattr(settings, "COOKIE_SECURE", False)
COOKIE_SAMESITE = getattr(settings, "COOKIE_SAMESITE", "Lax")


def _create_token(data: Dict[str, Any], expires_delta: timedelta) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_access_token(sub: int) -> str:
    return _create_token(
        data={"sub": str(sub), "type": "access"},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(sub: int) -> str:
    return _create_token(
        data={"sub": str(sub), "type": "refresh"},
        expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_token(token: str, expected_type: str) -> int:
    try:
        payload = jwt.decode(token, JWT_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        uid = payload.get("sub")

        if token_type != expected_type or uid is None:
            raise ValueError("Invalid token")
        return int(uid)
    except ExpiredSignatureError:
        raise ValueError("Token has expired")
    except JWTError:
        raise ValueError("Invalid token")


def set_auth_cookies(response, access_token: str, refresh_token: str) -> None:
    response.set_cookie(
        key=ACCESS_COOKIE_NAME,
        value=access_token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        max_age=7 * 24 * 60 * 60,
    )


def clear_auth_cookies(response) -> None:
    response.delete_cookie(ACCESS_COOKIE_NAME)
    response.delete_cookie(REFRESH_COOKIE_NAME)


def get_current_uid(request) -> int:
    token = request.COOKIES.get(ACCESS_COOKIE_NAME)
    if not token:
        raise ValueError("Not authenticated")
    return decode_token(token, expected_type="access")
