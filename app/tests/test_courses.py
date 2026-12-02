
TITLE = "Test Course"
DESCRIPTION = "This is a test course."


def test_course_creation(client, admin_headers):
    response = client.post(
        "/courses/",
        json={"title": TITLE, "description": DESCRIPTION},
        headers=admin_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == TITLE
    assert data["description"] == DESCRIPTION
    assert "id" in data


def test_course_creation_without_token(client):
    response = client.post(
        "/courses/",
        json={"title": TITLE, "description": DESCRIPTION},
    )

    assert response.status_code == 401


def test_course_creation_as_common_user(client, user_headers):
    response = client.post(
        "/courses/",
        json={"title": TITLE, "description": DESCRIPTION},
        headers=user_headers,
    )

    assert response.status_code == 403


def test_course_creation_duplicate(client, admin_headers):
    payload = {"title": TITLE, "description": DESCRIPTION}
    client.post("/courses/", json=payload, headers=admin_headers)

    response = client.post("/courses/", json=payload, headers=admin_headers)

    assert response.status_code == 400