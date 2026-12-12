from datetime import UTC, datetime, timedelta

import pytest

from app.core.errors import AuthenticationError
from app.core.security import PasswordHasher, TokenService

SECRET = "unit-test-secret-key-that-is-long-enough"


class TestPasswordHasher:
    def test_hash_is_not_the_plain_password(self):
        hashed = PasswordHasher().hash("s3cret-pass")

        assert hashed != "s3cret-pass"

    def test_verify_accepts_the_correct_password(self):
        hasher = PasswordHasher()

        assert hasher.verify("s3cret-pass", hasher.hash("s3cret-pass")) is True

    def test_verify_rejects_a_wrong_password(self):
        hasher = PasswordHasher()

        assert hasher.verify("wrong-pass", hasher.hash("s3cret-pass")) is False

    def test_configured_cost_factor_is_used(self):
        assert PasswordHasher(rounds=4).hash("s3cret-pass").startswith("$2b$04$")

    def test_verify_returns_false_for_a_malformed_hash(self):
        assert PasswordHasher().verify("s3cret-pass", "not-a-bcrypt-hash") is False


class TestTokenService:
    def test_issued_token_decodes_to_the_same_subject(self):
        tokens = TokenService(secret=SECRET, expire_minutes=5)

        token = tokens.create_access_token(subject="user-123")

        assert tokens.decode_subject(token) == "user-123"

    def test_token_signed_with_another_secret_is_rejected(self):
        token = TokenService(secret="another-secret-key-that-is-long-enough").create_access_token("u1")

        with pytest.raises(AuthenticationError):
            TokenService(secret=SECRET).decode_subject(token)

    def test_expired_token_is_rejected(self):
        issued_long_ago = datetime.now(UTC) - timedelta(hours=2)
        tokens = TokenService(secret=SECRET, expire_minutes=30)
        token = tokens.create_access_token("u1", now=issued_long_ago)

        with pytest.raises(AuthenticationError):
            tokens.decode_subject(token)

    def test_garbage_token_is_rejected(self):
        with pytest.raises(AuthenticationError):
            TokenService(secret=SECRET).decode_subject("not-a-jwt")
