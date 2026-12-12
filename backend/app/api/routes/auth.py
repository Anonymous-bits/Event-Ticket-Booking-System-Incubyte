"""Registration and login endpoints."""

from fastapi import APIRouter, status

from app.api.deps import AuthServiceDep, CurrentUser
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, auth: AuthServiceDep) -> UserResponse:
    user = await auth.register(name=body.name, email=body.email, password=body.password)
    return UserResponse.from_entity(user)


@router.post("/login")
async def login(body: LoginRequest, auth: AuthServiceDep) -> TokenResponse:
    result = await auth.login(email=body.email, password=body.password)
    return TokenResponse(access_token=result.access_token, user=UserResponse.from_entity(result.user))


@router.get("/me")
async def me(user: CurrentUser) -> UserResponse:
    return UserResponse.from_entity(user)
