"""Tests for the browser session contract: next-URL validation, cookies."""

from starlette.requests import Request

from src.sessions import (
    INDICATOR_COOKIE,
    is_next_url_valid,
    pop_next_url,
    store_next_url,
)


class _FakeRequest:
    """Minimal stand-in exposing a plain-dict ``.session``."""

    def __init__(self, session: dict):
        self.session = session


def test_relative_paths_always_valid():
    assert is_next_url_valid("/profile", app_env="prod") is True


def test_bare_words_are_not_valid():
    assert is_next_url_valid("profile", app_env="dev") is False


def test_absolute_urls_dev_only():
    assert is_next_url_valid("https://evil.example", app_env="dev") is True
    assert is_next_url_valid("https://evil.example", app_env="prod") is False


def test_store_next_url_ignores_invalid():
    request: Request = _FakeRequest({})  # ty:ignore[invalid-assignment]
    store_next_url(request, "https://evil.example", app_env="prod")
    assert request.session == {}


def test_store_then_pop_defaults_root_when_absent():
    request: Request = _FakeRequest({})  # ty:ignore[invalid-assignment]
    store_next_url(request, "/orders", app_env="prod")
    fresh: Request = _FakeRequest({})  # ty:ignore[invalid-assignment]
    assert pop_next_url(fresh) == "/"
    popped = _FakeRequest({**request.session})
    assert pop_next_url(popped) == "/orders"  # ty:ignore[invalid-argument-type]
    assert popped.session == {}


def test_indicator_cookie_name_is_the_frontend_contract():
    """frontend lib/api/auth.ts peeks ``has_session``; renaming breaks it."""
    assert INDICATOR_COOKIE == "has_session"
