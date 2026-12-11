
REGISTER_URL = "/api/auth/register"

VALID_USER = {
    "name": "Falak",
    "email": "falak@test.com",
    "password": "secret123"
}


def test_register_creates_user_and_returns_201(client):
    res = client.post(REGISTER_URL, json=VALID_USER)

    assert res.status_code == 201

    body = res.json()
    assert body["email"] == "falak@test.com"
    assert body["role"] == "user"
    assert "password" not in body
    assert "password_hash" not in body


def test_register_rejects_duplicate_email(client):
    client.post(REGISTER_URL, json=VALID_USER)

    res = client.post(REGISTER_URL, json=VALID_USER)

    assert res.status_code == 400
    assert res.json()["detail"] == "Email already registered"


def test_register_rejects_short_password(client):
    res = client.post(
        REGISTER_URL,
        json={**VALID_USER, "password": "123"}
    )

    assert res.status_code == 422


def test_register_cannot_create_admin(client):
    res = client.post(
        REGISTER_URL,
        json={**VALID_USER, "role": "admin"}
    )

    assert res.json()["role"] == "user"


LOGIN_URL = "/api/auth/login"


def test_login_returns_token_for_valid_credentials(client):
    client.post(REGISTER_URL, json=VALID_USER)

    res = client.post(
        LOGIN_URL,
        json={
            "email": "falak@test.com",
            "password": "secret123"
        }
    )

    assert res.status_code == 200
    assert res.json()["token_type"] == "bearer"
    assert res.json()["access_token"]


def test_login_rejects_wrong_password(client):
    client.post(REGISTER_URL, json=VALID_USER)

    res = client.post(
        LOGIN_URL,
        json={
            "email": "falak@test.com",
            "password": "wrong"
        }
    )

    assert res.status_code == 401
    assert res.json()["detail"] == "Invalid email or password"


def test_login_rejects_unknown_email(client):
    res = client.post(
        LOGIN_URL,
        json={
            "email": "nobody@test.com",
            "password": "secret123"
        }
    )

    assert res.status_code == 401
