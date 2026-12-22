"""Tests for the API key service: generation, limits, expiry, throttle.

The service's interface is create/list/delete/authenticate; these tests
cross that seam with a real DB session. Time is controlled by patching the
module-internal ``_now`` clock, not by changing the interface.
"""

from datetime import datetime, timedelta, timezone

import pytest

from src.models import ApiKey
from src.services import api_keys as svc
from src.services.api_keys import (
    ApiKeyLimitReached,
    InvalidExpiration,
    authenticate_api_key,
    create_api_key,
    delete_api_key,
    generate_api_key,
    list_api_keys,
)


def utc(*args, **kwargs) -> datetime:
    """Naive UTC instant, matching how the DB and the service store time."""
    return datetime(*args, tzinfo=timezone.utc, **kwargs).replace(tzinfo=None)


@pytest.fixture
def set_now(monkeypatch):
    """Override the service's module-internal clock."""

    def _set(instant: datetime) -> None:
        monkeypatch.setattr(svc, "_now", lambda: instant)

    return _set


# --- generate ------------------------------------------------------------
def test_generate_key_has_prefix():
    key = generate_api_key()
    assert key.startswith("mafsk_")
    assert len(key) > len("mafsk_") + 8


# --- create ---------------------------------------------------------------
def test_create_returns_plaintext_once_and_stores_hash(db, make_user):
    user = make_user()
    api_key, raw_key = create_api_key(db, user, name="ci", expires_at=None)
    assert raw_key.startswith("mafsk_")
    assert api_key.user_id == user.id
    assert api_key.name == "ci"
    assert api_key.key_hash != raw_key
    assert api_key.key_prefix == raw_key[: svc.KEY_DISPLAY_PREFIX_LENGTH]


def test_create_rejects_past_expiration(db, make_user):
    user = make_user()
    with pytest.raises(InvalidExpiration):
        create_api_key(db, user, "x", expires_at=utc(2000, 1, 1))


def test_create_rejects_expiration_beyond_limit(db, make_user, set_now):
    set_now(utc(2026, 1, 1))
    user = make_user()
    with pytest.raises(InvalidExpiration):
        create_api_key(db, user, "x", expires_at=utc(2026, 1, 1) + timedelta(days=366))


def test_create_allows_expiration_at_limit(db, make_user, set_now):
    set_now(utc(2026, 1, 1))
    user = make_user()
    api_key, _ = create_api_key(
        db, user, "x", expires_at=utc(2027, 1, 1) - timedelta(minutes=1)
    )
    assert api_key.expires_at is not None


def test_create_rejects_at_max_keys(db, make_user):
    user = make_user()
    for _ in range(svc.MAX_KEYS_PER_USER):
        create_api_key(db, user, "k", expires_at=None)
    with pytest.raises(ApiKeyLimitReached):
        create_api_key(db, user, "k", expires_at=None)
    assert len(list_api_keys(db, user)) == svc.MAX_KEYS_PER_USER


# --- list / delete --------------------------------------------------------
def test_list_returns_only_own_keys(db, make_user):
    alice, bob = make_user(), make_user()
    create_api_key(db, alice, "a1", expires_at=None)
    create_api_key(db, bob, "b1", expires_at=None)

    names = [key.name for key in list_api_keys(db, alice)]
    assert names == ["a1"]


def test_delete_own_key(db, make_user):
    user = make_user()
    api_key, _ = create_api_key(db, user, "k", expires_at=None)

    assert delete_api_key(db, user, api_key.id) is True
    assert list_api_keys(db, user) == []


def test_delete_other_users_key_returns_false(db, make_user):
    alice, bob = make_user(), make_user()
    api_key, _ = create_api_key(db, alice, "a", expires_at=None)
    assert delete_api_key(db, bob, api_key.id) is False
    assert len(list_api_keys(db, alice)) == 1


def test_delete_missing_key_returns_false(db, make_user):
    assert delete_api_key(db, make_user(), 999) is False


# --- authenticate ---------------------------------------------------------
def test_authenticate_rejects_foreign_prefix(db, make_user):
    assert authenticate_api_key(db, "sk_live_whatever") is None


def test_authenticate_unknown_key(db):
    assert authenticate_api_key(db, "mafsk_unknown") is None


def test_authenticate_valid_key_returns_owner(db, make_user, set_now):
    user = make_user()
    _, raw_key = create_api_key(db, user, "k", expires_at=None)
    assert authenticate_api_key(db, raw_key) is user


def test_authenticate_rejects_expired_key(db, make_user, set_now):
    set_now(utc(2026, 1, 1))
    user = make_user()
    _, raw_key = create_api_key(db, user, "k", expires_at=utc(2026, 1, 2))
    set_now(utc(2026, 1, 2, 12))
    assert authenticate_api_key(db, raw_key) is None


def test_authenticate_accepts_key_expiring_later_today(db, make_user, set_now):
    set_now(utc(2026, 1, 1))
    user = make_user()
    _, raw_key = create_api_key(db, user, "k", expires_at=utc(2026, 1, 1, 23, 59))
    set_now(utc(2026, 1, 1, 12))
    assert authenticate_api_key(db, raw_key) is user


def test_first_authentication_sets_last_used(db, make_user, set_now):
    user = make_user()
    _, raw_key = create_api_key(db, user, "k", expires_at=None)
    set_now(utc(2026, 1, 1, 12))
    authenticate_api_key(db, raw_key)
    key = db.query(ApiKey).one()
    assert key.last_used_at == utc(2026, 1, 1, 12)


def test_throttle_skips_touch_within_hour(db, make_user, set_now):
    set_now(utc(2026, 1, 1, 12))
    user = make_user()
    _, raw_key = create_api_key(db, user, "k", expires_at=None)
    authenticate_api_key(db, raw_key)

    set_now(utc(2026, 1, 1, 12, 30))
    authenticate_api_key(db, raw_key)
    assert db.query(ApiKey).one().last_used_at == utc(2026, 1, 1, 12)


def test_throttle_touches_again_after_hour(db, make_user, set_now):
    set_now(utc(2026, 1, 1, 12))
    user = make_user()
    _, raw_key = create_api_key(db, user, "k", expires_at=None)
    authenticate_api_key(db, raw_key)

    set_now(utc(2026, 1, 1, 12) + svc.LAST_USED_THROTTLE + timedelta(seconds=1))
    authenticate_api_key(db, raw_key)
    assert db.query(ApiKey).one().last_used_at == utc(
        2026, 1, 1, 12
    ) + svc.LAST_USED_THROTTLE + timedelta(seconds=1)
