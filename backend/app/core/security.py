"""Password hashing and JWT access tokens."""

from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from app.core.errors import AuthenticationError


class PasswordHasher:
    """Hashes passwords with bcrypt (salted, deliberately slow).

    ``rounds`` is the bcrypt cost factor; tests use a low value to stay fast.
    """

    def __init__(self, rounds: int = 12) -> None:
        self._rounds = rounds

    def hash(self, password: str) -> str:
        salt = bcrypt.gensalt(rounds=self._rounds)
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except ValueError:  # malformed hash stored in the database
            return False


class TokenService:
    """Issues and validates signed, expiring JWT access tokens."""

    def __init__(self, secret: str, algorithm: str = "HS256", expire_minutes: int = 60) -> None:
        self._secret = secret
        self._algorithm = algorithm
        self._expire = timedelta(minutes=expire_minutes)

    def create_access_token(self, subject: str, now: datetime | None = None) -> str:
        issued_at = now or datetime.now(UTC)
        payload = {"sub": subject, "iat": issued_at, "exp": issued_at + self._expire}
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def decode_subject(self, token: str) -> str:
        """Return the token subject (the user id) or raise ``AuthenticationError``."""
        try:
            payload = jwt.decode(token, self._secret, algorithms=[self._algorithm])
        except jwt.ExpiredSignatureError as exc:
            raise AuthenticationError("Token has expired") from exc
        except jwt.InvalidTokenError as exc:
            raise AuthenticationError("Invalid authentication token") from exc
        subject = payload.get("sub")
        if not subject:
            raise AuthenticationError("Invalid authentication token")
        return subject
