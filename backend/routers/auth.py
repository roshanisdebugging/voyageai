"""Accounts and sessions: /api/auth/*.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, HTTPException, Header, Depends, Response, Request
from typing import Callable, Optional
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from database import get_db
from models import LoginRequest, RegisterRequest, AuthUser
import auth
from rate_limiter import cache_user_session, invalidate_cached_session
import demo as _demo
from deps import (
    auth_login_limiter,
    auth_register_limiter,
    cookie_flags,
    COOKIE_NAME,
    extract_token_optional,
    general_limiter,
    get_current_user_or_guest,
    log_event,
    log_frontend_payload,
)


def set_session_cookie(response: Response, token: str, request: Optional[Request] = None):
    is_secure, samesite = cookie_flags(request)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        max_age=7 * 24 * 3600,
        expires=7 * 24 * 3600,
        samesite=samesite,
        secure=is_secure,
        path="/"
    )


def delete_session_cookie(response: Response, request: Optional[Request] = None):
    is_secure, samesite = cookie_flags(request)
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        samesite=samesite,
        secure=is_secure
    )


def build_auth_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/auth/register", dependencies=[Depends(auth_register_limiter)])
    async def register(req: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
        log_frontend_payload(
            endpoint="POST /api/auth/register",
            payload={"email": req.email, "name": req.name},
            user_email=req.email,
            usage_summary={
                "name, email & password": "User registration credentials. Hashes password with bcrypt and writes records to auth_users, user_profiles, user_preferences."
            }
        )
        clean_email = req.email.strip().lower()

        from models_db import AuthUserModel
        existing = db.query(AuthUserModel).filter(
            (AuthUserModel.email == clean_email)
            | (AuthUserModel.provider_user_id == clean_email)
            | (AuthUserModel.provider_user_id == f"email_{clean_email}")
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="An account with this email already exists.")

        try:
            token, auth_user, user_profile, user_prefs = await run_in_threadpool(auth.register_user, db, req)
            set_session_cookie(response, token, request)
            await cache_user_session(token, auth_user.id)
            return {
                "status": "success",
                "message": "User registered successfully",
                "token": token,
                "authUser": auth_user,
                "userProfile": user_profile,
                "userPreferences": user_prefs,
                "user": {
                    "id": auth_user.id,
                    "email": auth_user.email,
                    "name": f"{user_profile.firstName} {user_profile.lastName or ''}".strip()
                },
                "onboardingStep": "PREFERENCES"
            }
        except Exception as e:
            log_event(f"❌ Registration Execution Error: {str(e)}")
            raise HTTPException(status_code=400, detail=str(e))

    if _demo.demo_mode():
        @router.post("/api/auth/demo-login", dependencies=[Depends(auth_login_limiter)])
        async def demo_login(request: Request, response: Response, db: Session = Depends(get_db)):
            """DEMO_MODE only (the route isn't registered otherwise): a session for the seeded demo account."""
            if not _demo.demo_active():
                raise HTTPException(status_code=404, detail="Not Found")

            def _open():
                uid = _demo.demo_user_id(db)
                if not uid:
                    raise LookupError("demo account missing")
                token, _ = auth.create_session_record(db, uid)
                db.commit()
                user, profile, prefs = auth.get_session_user(db, token)
                return token, user, profile, prefs

            try:
                token, auth_user, user_profile, user_prefs = await run_in_threadpool(_open)
            except LookupError:
                raise HTTPException(status_code=503, detail="Demo account is not ready yet.")
            set_session_cookie(response, token, request)
            await cache_user_session(token, auth_user.id)
            return {"token": token, "authUser": auth_user, "userProfile": user_profile, "userPreferences": user_prefs}

    @router.post("/api/auth/login", dependencies=[Depends(auth_login_limiter)])
    async def login(req: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
        log_frontend_payload(
            endpoint="POST /api/auth/login",
            payload={"provider": req.provider, "isRegister": req.isRegister},
            user_email=req.email,
            usage_summary={
                "email & provider": f"User login credentials ({req.provider}). Used to look up or register user session in PostgreSQL."
            }
        )
        try:
            token, auth_user, user_profile, user_prefs = await run_in_threadpool(auth.authenticate_user, db, req)
            set_session_cookie(response, token, request)
            await cache_user_session(token, auth_user.id)
            return {
                "token": token,
                "authUser": auth_user,
                "userProfile": user_profile,
                "userPreferences": user_prefs
            }
        except Exception as e:
            log_event(f"❌ Login Execution Error: {str(e)}")
            raise HTTPException(status_code=400, detail=str(e))

    @router.get("/api/auth/me", dependencies=[Depends(general_limiter)])
    @router.get("/api/auth/session", dependencies=[Depends(general_limiter)])
    def get_auth_me(
        request: Request,
        response: Response,
        authorization: Optional[str] = Header(None),
        db: Session = Depends(get_db)
    ):
        """
        Returns active session data for authenticated users, or guest details if unauthenticated.
        """
        auth_user, user_profile, user_prefs, is_authenticated = get_current_user_or_guest(request, response, authorization, db)
        token = extract_token_optional(request, authorization)
        if is_authenticated:
            return {
                "authenticated": True,
                "token": token,
                "authUser": auth_user,
                "userProfile": user_profile,
                "userPreferences": user_prefs
            }
        return {
            "authenticated": False,
            "guestId": auth_user.id,
            "token": None,
            "authUser": None,
            "userProfile": None,
            "userPreferences": None
        }

    @router.post("/api/auth/logout")
    async def logout(
        request: Request,
        response: Response,
        authorization: Optional[str] = Header(None),
        db: Session = Depends(get_db)
    ):
        try:
            token = extract_token_optional(request, authorization)
            if token:
                await run_in_threadpool(auth.revoke_session, db, token)
                await invalidate_cached_session(token)
        except Exception:
            pass

        delete_session_cookie(response, request)
        log_event("🚪 POST /api/auth/logout | Cookie Deleted & Session Revoked")
        return {"message": "Logged out successfully"}

    return router
