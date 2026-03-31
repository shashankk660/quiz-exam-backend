from tests.conftest import register_and_login, auth_headers


def test_register_user(client):
    resp = client.post("/register", json={
        "username": "alice", "email": "alice@test.com",
        "password": "secret", "role": "instructor"
    })
    assert resp.status_code == 201
    assert resp.json()["username"] == "alice"


def test_login(client):
    client.post("/register", json={
        "username": "bob", "email": "bob@test.com",
        "password": "pass", "role": "instructor"
    })
    resp = client.post("/login", json={"username": "bob", "password": "pass"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_invalid_credentials(client):
    resp = client.post("/login", json={"username": "ghost", "password": "wrong"})
    assert resp.status_code == 401


def test_create_quiz(client):
    token = register_and_login(client)
    resp = client.post("/quizzes", json={
        "title": "Python Basics", "description": "Test your Python", "time_limit_minutes": 20
    }, headers=auth_headers(token))
    assert resp.status_code == 201
    assert resp.json()["title"] == "Python Basics"


def test_list_quizzes(client):
    token = register_and_login(client)
    client.post("/quizzes", json={"title": "Q1"}, headers=auth_headers(token))
    client.post("/quizzes", json={"title": "Q2"}, headers=auth_headers(token))
    resp = client.get("/quizzes", headers=auth_headers(token))
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_update_quiz(client):
    token = register_and_login(client)
    quiz = client.post("/quizzes", json={"title": "Old"}, headers=auth_headers(token)).json()
    resp = client.put(f"/quizzes/{quiz['id']}", json={"title": "New"}, headers=auth_headers(token))
    assert resp.json()["title"] == "New"


def test_delete_quiz(client):
    token = register_and_login(client)
    quiz = client.post("/quizzes", json={"title": "Temp"}, headers=auth_headers(token)).json()
    resp = client.delete(f"/quizzes/{quiz['id']}", headers=auth_headers(token))
    assert resp.status_code == 204


def test_create_question(client):
    token = register_and_login(client)
    resp = client.post("/questions", json={
        "text": "What is 2+2?",
        "marks": 1,
        "options": [
            {"text": "3", "is_correct": False},
            {"text": "4", "is_correct": True},
        ]
    }, headers=auth_headers(token))
    assert resp.status_code == 201
    assert resp.json()["text"] == "What is 2+2?"


def test_add_question_to_quiz(client):
    token = register_and_login(client)
    quiz = client.post("/quizzes", json={"title": "Math"}, headers=auth_headers(token)).json()
    question = client.post("/questions", json={
        "text": "1+1?",
        "options": [{"text": "1", "is_correct": False}, {"text": "2", "is_correct": True}]
    }, headers=auth_headers(token)).json()

    resp = client.post(
        f"/quizzes/{quiz['id']}/questions",
        json={"question_id": question["id"]},
        headers=auth_headers(token),
    )
    assert resp.status_code == 201


def test_student_cannot_create_quiz(client):
    token = register_and_login(client, username="student1", role="student")
    resp = client.post("/quizzes", json={"title": "Hack"}, headers=auth_headers(token))
    assert resp.status_code == 403
