

def test_register_and_login(client):
    response = client.post('/auth/register', json={
        'email': 'testuser@gmail.com',
        'password': '12345678'
    })
    assert response.status_code == 201
    assert response.json()['email'] == 'testuser@gmail.com'
    assert response.json()['role'] == 'user'

    response = client.post('/auth/login', data={
        'username': 'testuser@gmail.com',
        'password': '12345678'
    })
    assert response.status_code == 200
    assert 'access_token' in response.json()

def test_register_existing_user(client):
    response = client.post('/auth/register', json={
        'email': 'testuser@gmail.com',
        'password': '12345678'
    })
    assert response.status_code == 201

    response = client.post('/auth/register', json={
        'email': 'testuser@gmail.com',
        'password': '87654321'
    })
    assert response.status_code == 409

def test_login_invalid_credentials(client):
    response = client.post('/auth/login', data={
        'email': 'testuser@gmail.com',
        'password': 'wrongpassword'
    })
    assert response.status_code == 422


def test_google_login_creates_user(client, monkeypatch):
    monkeypatch.setattr(
        "crud.users.id_token.verify_oauth2_token",
        lambda *a, **k: {"email": "g@gmail.com", "email_verified": True},
    )
    r = client.post("/auth/google", json={"credential": "qualquer"})
    assert r.status_code == 200
    assert "access_token" in r.json()

    headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["role"] == "user"


def test_google_login_unverified_email(client, monkeypatch):
    monkeypatch.setattr(
        "crud.users.id_token.verify_oauth2_token",
        lambda *a, **k: {"email": "g@gmail.com", "email_verified": False},
    )
    r = client.post("/auth/google", json={"credential": "qualquer"})
    assert r.status_code == 401


def test_google_login_invalid_token(client):
    r = client.post("/auth/google", json={"credential": "token-falso"})
    assert r.status_code == 401


def test_google_user_cannot_login_with_password(client, monkeypatch):
    monkeypatch.setattr(
        "crud.users.id_token.verify_oauth2_token",
        lambda *a, **k: {"email": "g@gmail.com", "email_verified": True},
    )
    client.post("/auth/google", json={"credential": "qualquer"})
    r = client.post("/auth/login", data={"username": "g@gmail.com", "password": "qualquer"})
    assert r.status_code == 401