from tests.conftest import register_and_login, auth_headers


def _setup_published_quiz(client, instructor_token):
    """Helper: create a quiz, add a question, publish it. Returns (quiz_id, question_id, option_id)."""
    quiz = client.post("/quizzes", json={"title": "Science Quiz"}, headers=auth_headers(instructor_token)).json()

    question = client.post("/questions", json={
        "text": "What is H2O?",
        "marks": 2,
        "options": [
            {"text": "Oxygen", "is_correct": False},
            {"text": "Water", "is_correct": True},
            {"text": "Hydrogen", "is_correct": False},
        ]
    }, headers=auth_headers(instructor_token)).json()

    client.post(f"/quizzes/{quiz['id']}/questions",
                json={"question_id": question["id"]},
                headers=auth_headers(instructor_token))

    # Publish quiz
    client.put(f"/quizzes/{quiz['id']}", json={"is_published": True}, headers=auth_headers(instructor_token))

    correct_option = next(o for o in question["options"] if o["is_correct"])
    return quiz["id"], question["id"], correct_option["id"]


def test_start_attempt(client):
    instructor_token = register_and_login(client, "inst1", role="instructor")
    student_token = register_and_login(client, "stu1", role="student")
    quiz_id, _, _ = _setup_published_quiz(client, instructor_token)

    resp = client.post(f"/quizzes/{quiz_id}/attempt", headers=auth_headers(student_token))
    assert resp.status_code == 201
    assert resp.json()["quiz_id"] == quiz_id


def test_cannot_attempt_unpublished_quiz(client):
    instructor_token = register_and_login(client, "inst2", role="instructor")
    student_token = register_and_login(client, "stu2", role="student")

    quiz = client.post("/quizzes", json={"title": "Draft"}, headers=auth_headers(instructor_token)).json()
    resp = client.post(f"/quizzes/{quiz['id']}/attempt", headers=auth_headers(student_token))
    assert resp.status_code == 400


def test_submit_attempt_and_get_result(client):
    instructor_token = register_and_login(client, "inst3", role="instructor")
    student_token = register_and_login(client, "stu3", role="student")
    quiz_id, question_id, correct_option_id = _setup_published_quiz(client, instructor_token)

    attempt = client.post(f"/quizzes/{quiz_id}/attempt", headers=auth_headers(student_token)).json()

    result = client.post(f"/attempts/{attempt['id']}/submit", json={
        "answers": [{"question_id": question_id, "selected_option_id": correct_option_id}]
    }, headers=auth_headers(student_token)).json()

    assert result["score"] == 2.0
    assert result["percentage"] == 100.0
    assert result["passed"] is True


def test_wrong_answer_scores_zero(client):
    instructor_token = register_and_login(client, "inst4", role="instructor")
    student_token = register_and_login(client, "stu4", role="student")
    quiz_id, question_id, correct_option_id = _setup_published_quiz(client, instructor_token)

    attempt = client.post(f"/quizzes/{quiz_id}/attempt", headers=auth_headers(student_token)).json()

    wrong_option_id = correct_option_id - 1 if correct_option_id > 1 else correct_option_id + 1
    result = client.post(f"/attempts/{attempt['id']}/submit", json={
        "answers": [{"question_id": question_id, "selected_option_id": wrong_option_id}]
    }, headers=auth_headers(student_token)).json()

    assert result["score"] == 0.0
    assert result["passed"] is False


def test_cannot_submit_twice(client):
    instructor_token = register_and_login(client, "inst5", role="instructor")
    student_token = register_and_login(client, "stu5", role="student")
    quiz_id, question_id, correct_option_id = _setup_published_quiz(client, instructor_token)

    attempt = client.post(f"/quizzes/{quiz_id}/attempt", headers=auth_headers(student_token)).json()
    payload = {"answers": [{"question_id": question_id, "selected_option_id": correct_option_id}]}
    client.post(f"/attempts/{attempt['id']}/submit", json=payload, headers=auth_headers(student_token))
    resp = client.post(f"/attempts/{attempt['id']}/submit", json=payload, headers=auth_headers(student_token))
    assert resp.status_code == 400


def test_result_history(client):
    instructor_token = register_and_login(client, "inst6", role="instructor")
    student_token = register_and_login(client, "stu6", role="student")
    quiz_id, question_id, correct_option_id = _setup_published_quiz(client, instructor_token)

    # Login to get student id
    login_resp = client.post("/login", json={"username": "stu6", "password": "pass123"})
    from jose import jwt
    token_data = jwt.decode(login_resp.json()["access_token"],
                            options={"verify_signature": False})
    student_id = int(token_data["sub"])

    attempt = client.post(f"/quizzes/{quiz_id}/attempt", headers=auth_headers(student_token)).json()
    client.post(f"/attempts/{attempt['id']}/submit", json={
        "answers": [{"question_id": question_id, "selected_option_id": correct_option_id}]
    }, headers=auth_headers(student_token))

    resp = client.get(f"/results/{student_id}", headers=auth_headers(student_token))
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_leaderboard(client):
    instructor_token = register_and_login(client, "inst7", role="instructor")
    student_token = register_and_login(client, "stu7", role="student")
    quiz_id, question_id, correct_option_id = _setup_published_quiz(client, instructor_token)

    attempt = client.post(f"/quizzes/{quiz_id}/attempt", headers=auth_headers(student_token)).json()
    client.post(f"/attempts/{attempt['id']}/submit", json={
        "answers": [{"question_id": question_id, "selected_option_id": correct_option_id}]
    }, headers=auth_headers(student_token))

    resp = client.get("/leaderboard", headers=auth_headers(student_token))
    assert resp.status_code == 200
    assert len(resp.json()) >= 1
