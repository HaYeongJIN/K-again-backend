from typing import Annotated

from fastapi import Cookie, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.auth.core.jwt import verify_token
from app.auth.core.user_db import get_db
from app.auth.models.user_response import UserResponse
from app.auth.services.auth_service import AuthService


async def get_current_user(
    db: Annotated[Session, Depends(get_db)],
    authorization: Annotated[str | None, Header()] = None,
    session: Annotated[str | None, Cookie(alias="kagain_session")] = None,
) -> UserResponse:
    if authorization is not None and authorization.startswith("Bearer "):
        token = authorization.removeprefix("Bearer ")
    elif session:
        token = session
    else:
        raise HTTPException(
            status_code=401,
            detail="유효하지 않은 Authorization 헤더입니다.",
        )

    payload = verify_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="유효하지 않은 토큰입니다.",
        )

    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="토큰에 사용자 정보가 없습니다.",
        )

    auth_service = AuthService(db)
    return await auth_service.get_current_user(user_id)


async def get_optional_current_user(
    db: Annotated[Session, Depends(get_db)],
    authorization: Annotated[str | None, Header()] = None,
    session: Annotated[str | None, Cookie(alias="kagain_session")] = None,
) -> UserResponse | None:
    """Return the viewer when authenticated; public endpoints allow guests."""
    if authorization is not None and authorization.startswith("Bearer "):
        token = authorization.removeprefix("Bearer ")
    elif session:
        token = session
    else:
        return None
    payload = verify_token(token)
    user_id = payload.get("user_id") if payload else None
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid access token.")
    return await AuthService(db).get_current_user(user_id)
