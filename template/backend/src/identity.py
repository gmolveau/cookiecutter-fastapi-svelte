"""Identity resolution — turn presented credentials into an authenticated User.

This module is the single home for "who is the caller": bearer-vs-session
precedence (ADR-0002) and looking a User up by session subject. It is
deliberately decoupled from FastAPI's ``Request``: callers (the FastAPI
dependencies, which are the only HTTP adapters) pass the raw credentials
they extracted and translate ``NotAuthenticated`` into HTTP errors.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models import User
from src.services.api_keys import authenticate_api_key


class NotAuthenticated(Exception):
    """Raised when presented credentials do not resolve to a user."""


def lookup_user_by_sub(db: Session, sub: str | None) -> User | None:
    """Look up a User by their OIDC session subject."""
    if sub is None:
        return None
    return db.scalar(select(User).where(User.sub == sub))


def resolve_user(
    db: Session, *, bearer_token: str | None, session_sub: str | None
) -> User:
    """Resolve the authenticated User from presented credentials.

    A bearer token is authoritative: if one is presented it is the only thing
    consulted (an invalid bearer does NOT fall back to the session). With no
    bearer token, the session subject is used. Raises NotAuthenticated when
    nothing resolves to a user.
    """
    if bearer_token:
        user = authenticate_api_key(db, bearer_token)
        if user is None:
            raise NotAuthenticated
        return user
    user = lookup_user_by_sub(db, session_sub)
    if user is None:
        raise NotAuthenticated
    return user
