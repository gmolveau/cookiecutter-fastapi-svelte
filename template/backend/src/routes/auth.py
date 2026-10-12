import secrets
from typing import Annotated

import structlog
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import RedirectResponse
from starlette.requests import Request
from starlette.responses import JSONResponse

from src.config import Settings
from src.dependencies import SessionDep, SessionUserDep
from src.schemas.users import UserResponse
from src.services.users import get_effective_role, upsert_user
from src.sessions import (
    nonce_key,
    pop_next_url,
    set_logged_in_cookie,
    set_logged_out_cookie,
    store_next_url,
)

logger = structlog.get_logger(__name__)


def create_auth_router(oauth, settings: Settings) -> APIRouter:
    """Build the auth routes over the given OAuth provider client.

    No configuration reads happen at import time; this factory is used by
    ``create_app`` and by tests that hand in a stub provider.
    """
    router = APIRouter(prefix="/auth", tags=["Auth"])

    @router.get("/login")
    async def login_endpoint(
        request: Request, next_url: Annotated[str | None, Query(alias="next")] = None
    ):
        nonce = secrets.token_urlsafe(16)
        request.session[nonce_key] = nonce
        redirect_uri = request.url_for("authorize_endpoint")

        if next_url:
            store_next_url(request, next_url, settings.APP_ENV)

        return await oauth.keycloak.authorize_redirect(
            request, redirect_uri, nonce=nonce, prompt="login"
        )

    @router.get("/authorize", name="authorize_endpoint")
    async def authorize_endpoint(request: Request, db: SessionDep):
        nonce = request.session.pop(nonce_key, None)
        if not nonce:
            raise HTTPException(status_code=401, detail="Missing nonce")
        oidc_token = await oauth.keycloak.authorize_access_token(request)
        data = await oauth.keycloak.parse_id_token(oidc_token, nonce)
        if settings.OIDC_REQUIRE_EMAIL_VERIFIED and not data.get("email_verified"):
            return RedirectResponse(url="/email-not-verified")

        sub: str = data["sub"]
        name: str = data["name"]
        email: str = data["email"]
        group_names: list[str] = data.get("groups", [])

        upsert_user(db, sub=sub, name=name, email=email, group_names=group_names)
        logger.info("user.login", sub=sub, name=name, email=email)

        request.session["user"] = {"sub": sub}

        next_url = pop_next_url(request)
        response = RedirectResponse(url=next_url)
        set_logged_in_cookie(response, settings.SESSION_COOKIE_MAX_AGE)
        return response

    @router.get("/logout")
    def logout(request: Request) -> JSONResponse:
        user = request.session.get("user")
        if user:
            logger.info("user.logout", sub=user.get("sub"))
        request.session.clear()
        response = JSONResponse(content={"status": "logged out"})
        set_logged_out_cookie(response)
        return response

    @router.get("/me")
    def me(user: SessionUserDep) -> UserResponse:
        return UserResponse(name=user.name, role=get_effective_role(user))

    return router
