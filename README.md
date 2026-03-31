# 🎓 Quiz & Exam Backend Platform

A FastAPI backend for online quizzes — instructors create quizzes, students attempt them, scores are calculated automatically.

---

## 📁 Project Structure

```
quiz_exam_backend/
├── app/
│   ├── main.py          # FastAPI app entry point
│   ├── database.py      # SQLAlchemy engine & session
│   ├── models.py        # ORM table definitions
│   ├── schemas.py       # Pydantic v2 schemas
│   ├── crud.py          # DB operations & score logic
│   ├── auth_utils.py    # JWT creation & dependency guards
│   └── routes/
│       ├── auth.py      # POST /register, POST /login
│       ├── quizzes.py   # CRUD quizzes + add questions + start attempt
│       ├── questions.py # Question bank CRUD
│       └── attempts.py  # Submit attempt, results, leaderboard
├── tests/
│   ├── conftest.py      # Fixtures & helpers
│   ├── test_quizzes.py  # Quiz & question tests
│   └── test_attempts.py # Attempt, submit & result tests
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## 🗄️ Database Schema

| Table           | Description                                  |
|-----------------|----------------------------------------------|
| `users`         | Registered users (student / instructor / admin) |
| `quizzes`       | Quiz metadata created by instructors         |
| `questions`     | Question bank (reusable across quizzes)      |
| `options`       | Answer options per question (MCQ)            |
| `quiz_questions`| Many-to-many: quiz ↔ question                |
| `attempts`      | A student's single attempt at a quiz         |
| `answers`       | Answers submitted within an attempt          |
| `results`       | Calculated score after submission            |

---

## 🔌 API Reference

### Auth
| Method | Endpoint      | Role     | Description          |
|--------|---------------|----------|----------------------|
| POST   | `/register`   | Public   | Register a new user  |
| POST   | `/login`      | Public   | Get JWT token        |

### Quizzes
| Method | Endpoint                      | Role                  | Description                  |
|--------|-------------------------------|-----------------------|------------------------------|
| POST   | `/quizzes`                    | instructor / admin    | Create quiz                  |
| GET    | `/quizzes`                    | Any authenticated     | List all quizzes             |
| GET    | `/quizzes/{id}`               | Any authenticated     | Get single quiz              |
| PUT    | `/quizzes/{id}`               | instructor / admin    | Update / publish quiz        |
| DELETE | `/quizzes/{id}`               | instructor / admin    | Delete quiz                  |
| POST   | `/quizzes/{id}/questions`     | instructor / admin    | Add question from bank       |
| GET    | `/quizzes/{id}/questions`     | Any authenticated     | List quiz questions          |
| POST   | `/quizzes/{id}/attempt`       | student / admin       | Start attempt                |

### Questions (Bank)
| Method | Endpoint             | Role               | Description           |
|--------|----------------------|--------------------|-----------------------|
| POST   | `/questions`         | instructor / admin | Create question       |
| GET    | `/questions`         | instructor / admin | List all questions    |
| GET    | `/questions/{id}`    | instructor / admin | Get single question   |

### Attempts & Results
| Method | Endpoint                       | Role              | Description              |
|--------|--------------------------------|-------------------|--------------------------|
| POST   | `/attempts/{id}/submit`        | student / admin   | Submit answers           |
| GET    | `/results/{user_id}`           | student (own) / admin | Result history      |
| GET    | `/leaderboard`                 | Any authenticated | Top scores across quizzes|

---

## 🚀 Local Setup

```bash
# 1. Clone / unzip the project
cd quiz_exam_backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the server
uvicorn app.main:app --reload

# 5. Visit interactive docs
# http://127.0.0.1:8000/docs
```

---

## 🐳 Docker

```bash
docker build -t quiz-backend .
docker run -p 8000:8000 quiz-backend
```

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

---

## 🔑 Authentication Flow

1. **Register** → `POST /register` with `{ username, email, password, role }`
2. **Login** → `POST /login` → receive `access_token`
3. **Authorize** → add header `Authorization: Bearer <token>` to all protected routes

Roles: `student` | `instructor` | `admin`

---

## 📋 Typical Workflow

```
Instructor:
  POST /register  (role: instructor)
  POST /login
  POST /questions          ← create questions in bank
  POST /quizzes            ← create quiz
  POST /quizzes/{id}/questions  ← add questions to quiz
  PUT  /quizzes/{id}       ← publish quiz (is_published: true)

Student:
  POST /register  (role: student)
  POST /login
  GET  /quizzes            ← browse published quizzes
  POST /quizzes/{id}/attempt   ← start attempt
  POST /attempts/{id}/submit   ← submit answers → instant result
  GET  /results/{user_id}      ← view past results
  GET  /leaderboard            ← see rankings
```

---

## 📮 Postman Collection

Import `Quiz_Exam_Backend.postman_collection.json` and set the `base_url` variable to `http://localhost:8000`.

After login, copy the `access_token` and paste it into the collection's Bearer Token field.
