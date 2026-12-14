
TITLE = "Test Course"
DESCRIPTION = "This is a test course."



def create_course(client, headers, title=TITLE, description=DESCRIPTION):
    return client.post(
        "/courses/",
        json={"title": title, "description": description},
        headers=headers,
    )


def test_course_creation(client, admin_headers):
    response = create_course(client, admin_headers)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == TITLE
    assert data["description"] == DESCRIPTION
    assert "id" in data


def test_course_creation_without_token(client):
    # Sem header de autorização: a rota deve barrar
    response = client.post(
        "/courses/",
        json={"title": TITLE, "description": DESCRIPTION},
    )

    assert response.status_code == 401


def test_course_creation_with_invalid_token(client):
    response = client.post(
        "/courses/",
        json={"title": TITLE, "description": DESCRIPTION},
        headers={"Authorization": "Bearer token.invalido.aqui"},
    )

    assert response.status_code == 401


def test_course_creation_as_common_user(client, user_headers):
    
    response = create_course(client, user_headers)

    assert response.status_code == 403


def test_course_creation_duplicate(client, admin_headers):
    create_course(client, admin_headers)

    response = create_course(client, admin_headers)

    assert response.status_code == 400


def test_course_creation_missing_title(client, admin_headers):
    # Faltando campo obrigatório: o Pydantic rejeita com 422
    response = client.post(
        "/courses/",
        json={"description": DESCRIPTION},
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_course_creation_rejects_blank_title(client, admin_headers):
    response = create_course(client, admin_headers, title="   ")

    assert response.status_code == 422


def test_get_courses_empty(client, user_headers):
    response = client.get("/courses/", headers=user_headers)

    assert response.status_code == 200
    assert response.json() == []


def test_get_courses(client, admin_headers):
    create_course(client, admin_headers)

    response = client.get("/courses/", headers=admin_headers)

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == TITLE


def test_get_courses_multiple(client, admin_headers):
    create_course(client, admin_headers, title="Curso A")
    create_course(client, admin_headers, title="Curso B")

    response = client.get("/courses/", headers=admin_headers)

    assert response.status_code == 200
    titles = [course["title"] for course in response.json()]
    assert "Curso A" in titles
    assert "Curso B" in titles
    assert len(titles) == 2


def test_get_courses_as_common_user(client, admin_headers, user_headers):
    # Usuário comum PODE listar (só criar/editar/remover é de admin)
    create_course(client, admin_headers)

    response = client.get("/courses/", headers=user_headers)

    assert response.status_code == 200


def test_get_courses_without_token(client):
    response = client.get("/courses/")

    assert response.status_code == 401


# ===============================================================
# GET /courses/{id}  (buscar um)
# ===============================================================
def test_get_course_by_id(client, admin_headers):
    course_id = create_course(client, admin_headers).json()["id"]

    response = client.get(f"/courses/{course_id}", headers=admin_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == course_id
    assert data["title"] == TITLE
    assert data["description"] == DESCRIPTION


def test_get_course_not_found(client, user_headers):
    response = client.get("/courses/999", headers=user_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Curso não encontrado"


def test_get_course_invalid_id(client, user_headers):
    response = client.get("/courses/abc", headers=user_headers)

    assert response.status_code == 422


def test_get_course_by_id_without_token(client):
    response = client.get("/courses/1")

    assert response.status_code == 401

def test_course_update(client, admin_headers):
    course_id = create_course(client, admin_headers).json()["id"]

    response = client.put(
        f"/courses/{course_id}",
        json={"title": "Updated Title", "description": "Updated Description"},
        headers=admin_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == course_id
    assert data["title"] == "Updated Title"
    assert data["description"] == "Updated Description"


def test_course_update_is_persisted(client, admin_headers):
    course_id = create_course(client, admin_headers).json()["id"]
    client.put(
        f"/courses/{course_id}",
        json={"title": "Updated Title", "description": "Updated Description"},
        headers=admin_headers,
    )

    response = client.get(f"/courses/{course_id}", headers=admin_headers)

    assert response.json()["title"] == "Updated Title"


def test_course_update_not_found(client, admin_headers):
    response = client.put(
        "/courses/999",
        json={"title": "X", "description": "Y"},
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_course_update_without_token(client):
    # O require_admin roda ANTES de buscar o curso, por isso o id nem precisa existir
    response = client.put("/courses/1", json={"title": "X", "description": "Y"})

    assert response.status_code == 401

def test_course_update_as_common_user(client, user_headers):
    response = client.put(
        "/courses/1",
        json={"title": "X", "description": "Y"},
        headers=user_headers,
    )

    assert response.status_code == 403



def test_course_deletion(client, admin_headers):
    course_id = create_course(client, admin_headers).json()["id"]

    response = client.delete(f"/courses/{course_id}", headers=admin_headers)

    assert response.status_code == 204


def test_course_deletion_removes_course(client, admin_headers):
    # Depois de deletar, o curso não pode mais existir
    course_id = create_course(client, admin_headers).json()["id"]
    client.delete(f"/courses/{course_id}", headers=admin_headers)

    response = client.get(f"/courses/{course_id}", headers=admin_headers)

    assert response.status_code == 404


def test_course_deletion_twice(client, admin_headers):
    # Segunda tentativa: o curso já não existe -> 404
    course_id = create_course(client, admin_headers).json()["id"]
    client.delete(f"/courses/{course_id}", headers=admin_headers)

    response = client.delete(f"/courses/{course_id}", headers=admin_headers)

    assert response.status_code == 404


def test_course_deletion_not_found(client, admin_headers):
    response = client.delete("/courses/999", headers=admin_headers)

    assert response.status_code == 404


def test_course_deletion_without_token(client):
    response = client.delete("/courses/1")

    assert response.status_code == 401


def test_course_deletion_as_common_user(client, user_headers):
    response = client.delete("/courses/1", headers=user_headers)

    assert response.status_code == 403