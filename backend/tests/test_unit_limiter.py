"""
Unit tests for extensions/limiter.py — specifically _rate_limit_key(),
which selects the Flask-Limiter key: JWT identity when available,
falling back to remote IP address.

Tier 1 (pure unit) — _rate_limit_key() is called directly, not through
an actual rate-limited route, so mock_llm/db_session/auth_headers aren't needed.
"""
from unittest.mock import patch
from extensions.limiter import _rate_limit_key


class TestRateLimitKey:
    def test_uses_jwt_identity_when_present(self, app):
        with app.test_request_context("/"):
            with patch("extensions.limiter.get_jwt_identity", return_value="user-123"):
                assert _rate_limit_key() == "user: user-123"

    def test_falls_back_to_ip_when_identity_is_falsy(self, app):
        with app.test_request_context("/"):
            with patch("extensions.limiter.get_jwt_identity", return_value=None), \
                 patch("extensions.limiter.get_remote_address", return_value="127.0.0.1"):
                assert _rate_limit_key() == "127.0.0.1"

    def test_falls_back_to_ip_when_get_jwt_identity_raises(self, app):
        with app.test_request_context("/"):
            with patch("extensions.limiter.get_jwt_identity", side_effect=RuntimeError("no JWT")), \
                 patch("extensions.limiter.get_remote_address", return_value="10.0.0.1"):
                assert _rate_limit_key() == "10.0.0.1"