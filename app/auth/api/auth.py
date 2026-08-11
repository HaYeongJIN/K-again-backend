import os
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.auth.core.user_db import get_db
from app.auth.dependencies import get_current_user
from app.auth.models.google_login_request import GoogleLoginRequest
from app.auth.models.login_response import LoginResponse
from app.auth.models.naver_exchange_request import NaverExchangeRequest
from app.auth.models.user_response import UserResponse
from app.auth.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get("/naver/login")
async def naver_login(db: Session = Depends(get_db)) -> RedirectResponse:
    state_value = AuthService(db).create_naver_login_state()
    params = {
        "response_type": "code",
        "client_id": os.getenv("NAVER_CLIENT_ID"),
        "redirect_uri": os.getenv("NAVER_REDIRECT_URI"),
        "state": state_value,
    }
    login_url = "https://nid.naver.com/oauth2.0/authorize?" + urlencode(params)
    return RedirectResponse(url=login_url, status_code=status.HTTP_302_FOUND)


@router.get("/naver/callback")
async def naver_callback(
    code: str,
    state: str,
    db: Session = Depends(get_db),
) -> RedirectResponse:
    try:
        exchange_code = await AuthService(db).complete_naver_oauth(
            code=code,
            state=state,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    callback_url = f"kagain://login?{urlencode({'code': exchange_code})}"
    return RedirectResponse(url=callback_url, status_code=status.HTTP_302_FOUND)


@router.post("/naver/exchange", response_model=LoginResponse)
async def exchange_naver_login(
    request: NaverExchangeRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    try:
        return await AuthService(db).exchange_naver_login_code(request.code)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@router.post("/google/login", response_model=LoginResponse)
async def google_login(
    request: GoogleLoginRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    return await AuthService(db).login_google(request.id_token)


@router.get("/me")
async def get_me(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    return current_user
