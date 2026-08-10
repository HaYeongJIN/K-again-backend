import os
import secrets
from urllib.parse import urlencode

from fastapi import APIRouter, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.auth.core.user_db import get_db
from app.auth.models.login_response import LoginResponse
from app.auth.models.token import LoginRequest
from app.auth.services.auth_service import AuthService

from app.auth.models.google_login_request import (
    GoogleLoginRequest,
)
from urllib.parse import quote

from app.auth.dependencies import get_current_user
from app.auth.models.user_response import UserResponse

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.get("/naver/login")
async def naver_login():
    state = secrets.token_urlsafe(16)

    params = {
        "response_type": "code",
        "client_id": os.getenv("NAVER_CLIENT_ID"),
        "redirect_uri": os.getenv("NAVER_REDIRECT_URI"),
        "state": state,
    }

    login_url = (
        "https://nid.naver.com/oauth2.0/authorize?"
        + urlencode(params)
    )

    return RedirectResponse(url=login_url)


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    auth_service = AuthService(db)
    return await auth_service.login_naver(
        request.code,
        request.state,
    )

@router.get("/naver/callback")
async def naver_callback(
    code: str,
    state: str,
    db: Session = Depends(get_db)
):
    auth_service = AuthService(db)

    login_response = await auth_service.login_naver(
        code,
        state,
    )

    token = quote(login_response.access_token)

    return RedirectResponse(
        url=f"kagain://login?access_token={token}"
    )


@router.post(
    "/google/login",
    response_model=LoginResponse,
)
async def google_login(
    request: GoogleLoginRequest,
    db: Session = Depends(get_db),
):
    auth_service = AuthService(db)

    return await auth_service.login_google(
        request.id_token,
    )

@router.get("/me")
async def get_me(
    current_user: UserResponse = Depends(get_current_user),
):
    return current_user
