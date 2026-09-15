import os
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.auth.core.user_db import get_db
from app.auth.core.jwt import verify_token
from app.auth.dependencies import get_current_user
from app.auth.models.google_login_request import GoogleLoginRequest
from app.auth.models.consent_request import ConsentRequest
from app.auth.models.login_response import LoginResponse
from app.auth.models.naver_exchange_request import NaverExchangeRequest
from app.auth.models.user_response import UserResponse
from app.auth.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])
WEB_APP_URL = os.getenv("WEB_APP_URL", "http://localhost:5173").rstrip("/")
WEB_SESSION_COOKIE_SECURE = os.getenv("WEB_SESSION_COOKIE_SECURE", "false").lower() == "true"


@router.get("/naver/login")
async def naver_login(client: str = "android", db: Session = Depends(get_db)) -> RedirectResponse:
    if client not in {"android", "web"}:
        raise HTTPException(status_code=400, detail="Unsupported login client.")
    state_value = AuthService(db).create_naver_login_state(client)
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

    if state.startswith("web."):
        response = RedirectResponse(url=f"{WEB_APP_URL}/auth/callback?status=success")
        response.set_cookie("kagain_session", (await AuthService(db).exchange_naver_login_code(exchange_code)).access_token, httponly=True, secure=WEB_SESSION_COOKIE_SECURE, samesite="lax", path="/")
        return response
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


@router.post("/web/google/login", response_model=UserResponse)
async def web_google_login(
    request: GoogleLoginRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> UserResponse:
    login_response = await AuthService(db).login_google(request.id_token)
    response.set_cookie(
        "kagain_session",
        login_response.access_token,
        httponly=True,
        secure=WEB_SESSION_COOKIE_SECURE,
        samesite="lax",
        path="/",
    )
    payload = verify_token(login_response.access_token)
    if payload is None or payload.get("user_id") is None:
        raise HTTPException(status_code=401, detail="유효하지 않은 로그인 토큰입니다.")
    return await AuthService(db).get_current_user(int(payload["user_id"]))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response) -> None:
    response.delete_cookie("kagain_session", path="/")


@router.get("/me")
async def get_me(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    return current_user


@router.post("/consent", response_model=UserResponse)
async def record_consent(
    request: ConsentRequest,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    if not request.agreed_to_terms_of_service or not request.agreed_to_privacy_policy:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both required consents must be accepted.",
        )
    return await AuthService(db).record_required_consents(
        current_user.id,
    )
