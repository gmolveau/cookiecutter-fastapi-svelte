"""Session cookie lifecycle and browser-session payload conventions.

One home for the browser-facing session contract: which cookies exist,
how long, and what lives inside the session payload (nonce, next URL).
Routes and dependencies construct cookies through this module so the
contract is never duplicated (see the frontend's ``has_session`` usage).
"""

from fastapi import Response
from starlette.requests import Request

next_url_key = "next_url"
nonce_key = "nonce"

INDICATOR_COOKIE = "has_session"


def set_logged_in_cookie(response: Response, max_age: int) -> None:
    """Mark the browser as having a live session (non-httponly, SPA indicator)."""
    response.set_cookie(
        key=INDICATOR_COOKIE,
        value="1",
        max_age=max_age,
        httponly=False,
        samesite="lax",
    )


def set_logged_out_cookie(response: Response) -> None:
    """Remove the logged-in indicator."""
    response.delete_cookie(key=INDICATOR_COOKIE)


def is_next_url_valid(url: str, app_env: str) -> bool:
    """Accept relative paths; in dev also accept any absolute URL."""
    from urllib.parse import urlparse

    parsed = urlparse(url)
    if not parsed.scheme and not parsed.netloc:
        return url.startswith("/")
    if app_env == "dev":
        return bool(parsed.scheme and parsed.netloc)
    return False


def store_next_url(request: Request, url: str, app_env: str) -> None:
    """Remember a valid post-login redirect target in the session."""
    if is_next_url_valid(url, app_env):
        request.session[next_url_key] = url


def pop_next_url(request: Request) -> str:
    """Return the post-login redirect target, defaulting to ``/``."""
    return request.session.pop(next_url_key, "/")
