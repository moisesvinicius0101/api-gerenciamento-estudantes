
import pytest

EMAIL = "testuser@gmail.com"
PASSWORD = "SenhaForte1!"
GOOGLE_EMAIL = "g@gmail.com"
VERIFY_PATH = "crud.users.id_token.verify_oauth2_token"


# ---------- helpers ----------

def register(client, email=EMAIL, password=PASSWORD, **extra):
    return client.post(
        "/auth/register",
        json={"email": email, "password": password, **extra},
    )


def login(client, email=EMAIL, password=PASSWORD):
    # OAuth2PasswordRequestForm exige o campo "username"
    return client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def mock_google(monkeypatch, email=GOOGLE_EMAIL, verified=True):
    monkeypatch.setattr(
        VERIFY_PATH,
        lambda *a, **k: {"email": email, "email_verified": verified},
    )


# ---------- registro ----------

def test_register_success(client):
    response = register(client)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == EMAIL
    assert body["role"] == "user"
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_existing_user(client):
    assert register(client).status_code == 201

    response = register(client, password="OutraSenha2!")

    assert response.status_code == 409


@pytest.mark.parametrize("email", ["invalido", "sem@dominio", "@gmail.com", ""])
def test_register_invalid_email(client, email):
    response = register(client, email=email)

    assert response.status_code == 422


def test_register_missing_password(client):
    response = client.post("/auth/register", json={"email": EMAIL})

    assert response.status_code == 422


@pytest.mark.parametrize(
    "password",
    ["senhaforte1!", "SenhaForte!", "SenhaForte1", "S3!abc"],
)
def test_register_rejects_weak_password(client, password):
    response = register(client, password=password)

    assert response.status_code == 422


def test_register_rejects_disposable_email(client):
    response = register(client, email="usuario@mailinator.com")

    assert response.status_code == 422


def test_register_cannot_set_role(client):
    response = register(client, email="hacker@gmail.com", role="admin")

    # Ou ignora o campo (201 com role "user") ou rejeita (422)
    assert response.status_code in (201, 422)
    if response.status_code == 201:
        assert response.json()["role"] == "user"


# ---------- login ----------

def test_login_success(client):
    register(client)

    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["token_type"].lower() == "bearer"


def test_login_wrong_password(client):
    register(client)

    response = login(client, password="wrongpassword")

    assert response.status_code == 401


def test_login_unknown_user(client):
    response = login(client, email="naoexiste@gmail.com")

    assert response.status_code == 401


def test_login_rate_limit_is_per_client_ip_and_returns_retry_after(client, monkeypatch):
    monkeypatch.setattr("routers.auth.crud_users.authenticate_user", lambda *args: None)

    for attempt in range(15):
        response = client.post(
            "/auth/login",
            data={"username": EMAIL, "password": "wrongpassword"},
            headers={"X-Forwarded-For": f"198.51.100.{attempt + 1}"},
        )
        assert response.status_code == 401

    response = client.post(
        "/auth/login",
        data={"username": EMAIL, "password": "wrongpassword"},
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.status_code == 429
    assert int(response.headers["retry-after"]) > 0
    assert response.headers["access-control-expose-headers"] == "Retry-After"


def test_login_missing_username_field(client):
    # Mandar "email" em vez de "username" é erro de validação do formulário
    response = client.post(
        "/auth/login",
        data={"email": EMAIL, "password": PASSWORD},
    )

    assert response.status_code == 422


# ---------- /auth/me ----------

def test_me_with_valid_token(client):
    register(client)
    token = login(client).json()["access_token"]

    response = client.get("/auth/me", headers=auth_headers(token))

    assert response.status_code == 200
    assert response.json()["email"] == EMAIL
    assert response.json()["role"] == "user"


def test_me_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_me_with_invalid_token(client):
    response = client.get("/auth/me", headers=auth_headers("token.invalido.aqui"))

    assert response.status_code == 401


# ---------- login com Google ----------

def test_google_login_creates_user(client, monkeypatch):
    mock_google(monkeypatch)

    response = client.post("/auth/google", json={"credential": "qualquer"})

    assert response.status_code == 200
    token = response.json()["access_token"]

    me = client.get("/auth/me", headers=auth_headers(token))
    assert me.status_code == 200
    assert me.json()["email"] == GOOGLE_EMAIL
    assert me.json()["role"] == "user"


def test_google_login_twice_reuses_user(client, monkeypatch):
    mock_google(monkeypatch)

    first = client.post("/auth/google", json={"credential": "qualquer"})
    second = client.post("/auth/google", json={"credential": "qualquer"})

    assert first.status_code == 200
    assert second.status_code == 200

    id_first = client.get(
        "/auth/me", headers=auth_headers(first.json()["access_token"])
    ).json()["id"]
    id_second = client.get(
        "/auth/me", headers=auth_headers(second.json()["access_token"])
    ).json()["id"]
    assert id_first == id_second


def test_google_login_unverified_email(client, monkeypatch):
    mock_google(monkeypatch, verified=False)

    response = client.post("/auth/google", json={"credential": "qualquer"})

    assert response.status_code == 401


def test_google_login_invalid_token(client, monkeypatch):
    def fake_verify(*args, **kwargs):
        raise ValueError("token inválido")

    monkeypatch.setattr(VERIFY_PATH, fake_verify)

    response = client.post("/auth/google", json={"credential": "token-falso"})

    assert response.status_code == 401


def test_google_login_missing_credential(client):
    response = client.post("/auth/google", json={})

    assert response.status_code == 422


def test_google_user_cannot_login_with_password(client, monkeypatch):
    mock_google(monkeypatch)
    client.post("/auth/google", json={"credential": "qualquer"})

    response = login(client, email=GOOGLE_EMAIL, password="qualquer")

    assert response.status_code == 401