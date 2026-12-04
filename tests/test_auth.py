from tests.conftest import auth_header, register


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_register_hides_password(client):
    r = register(client)
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "a@example.com"
    assert "password" not in body and "hashed_password" not in body


def test_register_duplicate_email_conflict(client):
    register(client)
    assert register(client).status_code == 409


def test_register_invalid_email(client):
    assert register(client, email="not-an-email").status_code == 422


def test_login_wrong_password(client):
    register(client)
    r = client.post("/auth/login", data={"username": "a@example.com", "password": "bad"})
    assert r.status_code == 401


def test_login_unknown_user(client):
    r = client.post("/auth/login", data={"username": "x@example.com", "password": "pass1234"})
    assert r.status_code == 401


def test_me_returns_current_user(client):
    h = auth_header(client)
    r = client.get("/auth/me", headers=h)
    assert r.status_code == 200 and r.json()["email"] == "a@example.com"


def test_protected_routes_reject_missing_or_bad_token(client):
    assert client.get("/auth/me").status_code == 401
    r = client.get("/auth/me", headers={"Authorization": "Bearer garbage"})
    assert r.status_code == 401


def test_register_rejects_short_password(client):
    assert register(client, password="short").status_code == 422
