"""Keycloak OIDC client wiring.

Importing this module is cheap; no settings are read until ``build_oauth_client``
is called (typically from ``create_app`` or a test). Building the client here —
not in an import statement — is what makes the auth routes importable without a
configured environment.
"""

from authlib.integrations.starlette_client import OAuth

from src.config import Settings


def build_oauth_client(settings: Settings) -> OAuth:
    """Register the Keycloak provider and return the configured client."""
    oauth = OAuth()
    oauth.register(
        name="keycloak",
        client_id=settings.OIDC_CLIENT_ID,
        client_secret=settings.OIDC_CLIENT_SECRET,
        authorize_url=settings.OIDC_AUTHORIZE_URL,
        access_token_url=settings.OIDC_ACCESS_TOKEN_URL,
        jwks_uri=settings.OIDC_JWT_URL,
        client_kwargs={"scope": "openid email profile"},
    )
    return oauth
