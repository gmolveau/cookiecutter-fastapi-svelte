"""Reusable FastAPI dependencies."""

from typing import Annotated

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from starlette.requests import Request

from src.database import get_db
from src.identity import NotAuthenticated, resolve_user
from src.models import User
from src.services.users import get_effective_role

SessionDep = Annotated[Session, Depends(get_db)]

ADMIN_ROLES = {"admin", "superadmin"}


def _extract_bearer_token(request: Request) -> str | None:
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    return token if scheme.lower() == "bearer" and token else None


def _resolve_request_user(request: Request, db: Session, *, allow_bearer: bool) -> User:
    """Shared dependency adapter: resolve, translate NotAuthenticated to 401.

    On stale-session failure without a bearer token, clear the cookie so the
    browser drops the dead session.
    """
    bearer_token = _extract_bearer_token(request) if allow_bearer else None
    session_user = request.session.get("user")
    session_sub = session_user.get("sub") if session_user else None
    try:
        return resolve_user(db, bearer_token=bearer_token, session_sub=session_sub)
    except NotAuthenticated:
        if bearer_token is None and session_user:
            request.session.clear()
        raise HTTPException(status_code=401, detail="Not authenticated") from None


def get_current_user_from_session(
    request: Request, db: Session = Depends(get_db)
) -> User:
    """Return the logged-in User, or raise 401 if not authenticated.

    Session credentials only: no bearer token is consulted.
    """
    return _resolve_request_user(request, db, allow_bearer=False)


SessionUserDep = Annotated[User, Depends(get_current_user_from_session)]


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Return the User from an API key Bearer token, or fall back to the session.

    Raise 401 if neither yields an authenticated user.
    """
    return _resolve_request_user(request, db, allow_bearer=True)


CurrentUserDep = Annotated[User, Depends(get_current_user)]


def require_admin(user: CurrentUserDep) -> None:
    """Raise 401 if not logged in, 403 if not an admin."""
    if get_effective_role(user) not in ADMIN_ROLES:
        raise HTTPException(status_code=403, detail="Admin role required")


AdminDep = Depends(require_admin)
