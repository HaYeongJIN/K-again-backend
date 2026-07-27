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

    return RedirectResponse(login_url)@router.get("/naver/login")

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

    print("NAVER LOGIN URL:", login_url)

    return RedirectResponse(login_url)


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

    print("NAVER LOGIN URL:", login_url)

    return RedirectResponse(url=login_url)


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
    return await auth_service.login(request.code, request.state)


@router.get("/naver/callback", response_model=LoginResponse)
async def naver_callback(code: str, state: str, db: Session = Depends(get_db)):
    auth_service = AuthService(db)
    return await auth_service.login(code, state)
