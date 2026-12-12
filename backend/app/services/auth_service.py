"""Use cases for registering and authenticating users."""

from dataclasses import dataclass

from app.core.errors import AuthenticationError, ConflictError
from app.core.security import PasswordHasher, TokenService
from app.domain.models import Role, User
from app.domain.ports import UserRepository

INVALID_CREDENTIALS = "Invalid email or password"


@dataclass(frozen=True)
class LoginResult:
    access_token: str
    user: User


class AuthService:
    def __init__(
        self,
        users: UserRepository,
        hasher: PasswordHasher,
        tokens: TokenService,
        admin_emails: frozenset[str] = frozenset(),
    ) -> None:
        self._users = users
        self._hasher = hasher
        self._tokens = tokens
        self._admin_emails = admin_emails

    async def register(self, *, name: str, email: str, password: str) -> User:
        email = email.strip().lower()
        if await self._users.get_by_email(email) is not None:
            raise ConflictError("Email is already registered")
        role = Role.ADMIN if email in self._admin_emails else Role.USER
        return await self._users.add(
            name=name.strip(), email=email, password_hash=self._hasher.hash(password), role=role.value
        )

    async def login(self, *, email: str, password: str) -> LoginResult:
        user = await self._users.get_by_email(email.strip().lower())
        # Same message for unknown e-mail and wrong password to avoid user enumeration.
        if user is None or not self._hasher.verify(password, user.password_hash):
            raise AuthenticationError(INVALID_CREDENTIALS)
        return LoginResult(access_token=self._tokens.create_access_token(user.id), user=user)

    async def user_from_token(self, token: str) -> User:
        user = await self._users.get_by_id(self._tokens.decode_subject(token))
        if user is None:
            raise AuthenticationError("User no longer exists")
        return user
