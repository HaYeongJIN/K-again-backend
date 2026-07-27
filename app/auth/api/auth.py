from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.core.user_db import get_db
from app.auth.models.login_response import LoginResponse
from app.auth.models.token import LoginRequest
from app.auth.services.auth_service import AuthService

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/login",
    response_model=LoginResponse,
)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    auth_service = AuthService(db)

    return await auth_service.login(
        request.code,
        request.state,
    )


@router.get(
    "/naver/callback",
    response_model=LoginResponse,
)
async def naver_callback(
    code: str,
    state: str,
    db: Session = Depends(get_db),
):
    auth_service = AuthService(db)

    return await auth_service.login(
        code,
        state,
    )