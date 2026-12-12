from tests.conftest import ADMIN_EMAIL

REGISTER = "/api/auth/register"
LOGIN = "/api/auth/login"
ME = "/api/auth/me"


def _payload(email="alice@example.com", password="password123", name="Alice"):
    return {"name": name, "email": email, "password": password}


class TestRegister:
    async def test_registers_a_new_user_without_exposing_the_password(self, client):
        response = await client.post(REGISTER, json=_payload())

        assert response.status_code == 201
        body = response.json()
        assert body["email"] == "alice@example.com"
        assert body["name"] == "Alice"
        assert body["role"] == "user"
        assert body["id"]
        assert "password" not in body and "password_hash" not in body

    async def test_email_is_stored_in_lower_case(self, client):
        response = await client.post(REGISTER, json=_payload(email="Alice@Example.COM"))

        assert response.json()["email"] == "alice@example.com"

    async def test_configured_admin_email_gets_the_admin_role(self, client):
        response = await client.post(REGISTER, json=_payload(email=ADMIN_EMAIL))

        assert response.status_code == 201
        assert response.json()["role"] == "admin"

    async def test_duplicate_email_is_rejected(self, client):
        await client.post(REGISTER, json=_payload())

        response = await client.post(REGISTER, json=_payload(email="ALICE@example.com"))

        assert response.status_code == 409
        assert "already registered" in response.json()["detail"]

    async def test_invalid_email_is_rejected(self, client):
        response = await client.post(REGISTER, json=_payload(email="not-an-email"))

        assert response.status_code == 422

    async def test_short_password_is_rejected(self, client):
        response = await client.post(REGISTER, json=_payload(password="short"))

        assert response.status_code == 422


class TestLogin:
    async def test_returns_a_bearer_token_and_the_user(self, client):
        await client.post(REGISTER, json=_payload())

        response = await client.post(LOGIN, json={"email": "alice@example.com", "password": "password123"})

        assert response.status_code == 200
        body = response.json()
        assert body["token_type"] == "bearer"
        assert body["access_token"]
        assert body["user"]["email"] == "alice@example.com"

    async def test_wrong_password_is_rejected(self, client):
        await client.post(REGISTER, json=_payload())

        response = await client.post(LOGIN, json={"email": "alice@example.com", "password": "wrong-pass"})

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password"

    async def test_unknown_email_is_rejected_with_the_same_message(self, client):
        response = await client.post(LOGIN, json={"email": "ghost@example.com", "password": "password123"})

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password"


class TestCurrentUser:
    async def test_returns_the_logged_in_user(self, client, user_headers):
        response = await client.get(ME, headers=user_headers)

        assert response.status_code == 200
        assert response.json()["email"] == "alice@example.com"

    async def test_requires_a_token(self, client):
        response = await client.get(ME)

        assert response.status_code == 401

    async def test_rejects_an_invalid_token(self, client):
        response = await client.get(ME, headers={"Authorization": "Bearer nonsense"})

        assert response.status_code == 401
