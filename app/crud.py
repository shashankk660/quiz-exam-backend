from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from passlib.context import CryptContext
from app import models, schemas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ── Helpers ───────────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# ── Users ─────────────────────────────────────────────────────────────────────

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()


def create_user(db: Session, data: schemas.UserRegister):
    user = models.User(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password),
        role=data.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ── Quizzes ───────────────────────────────────────────────────────────────────

def create_quiz(db: Session, data: schemas.QuizCreate, creator_id: int):
    quiz = models.Quiz(**data.model_dump(), creator_id=creator_id)
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return quiz


def get_all_quizzes(db: Session):
    return db.query(models.Quiz).all()


def get_quiz(db: Session, quiz_id: int):
    return db.query(models.Quiz).filter(models.Quiz.id == quiz_id).first()


def update_quiz(db: Session, quiz_id: int, data: schemas.QuizUpdate):
    quiz = get_quiz(db, quiz_id)
    if not quiz:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(quiz, field, value)
    db.commit()
    db.refresh(quiz)
    return quiz


def delete_quiz(db: Session, quiz_id: int):
    quiz = get_quiz(db, quiz_id)
    if quiz:
        db.delete(quiz)
        db.commit()
    return quiz


# ── Questions ─────────────────────────────────────────────────────────────────

def create_question(db: Session, data: schemas.QuestionCreate, creator_id: int):
    question = models.Question(
        text=data.text,
        question_type=data.question_type,
        marks=data.marks,
        created_by=creator_id,
    )
    db.add(question)
    db.flush()
    for opt in data.options:
        option = models.Option(question_id=question.id, **opt.model_dump())
        db.add(option)
    db.commit()
    db.refresh(question)
    return question


def get_all_questions(db: Session):
    return db.query(models.Question).all()


def get_question(db: Session, question_id: int):
    return db.query(models.Question).filter(models.Question.id == question_id).first()


def add_question_to_quiz(db: Session, quiz_id: int, data: schemas.AddQuestionToQuiz):
    existing = (
        db.query(models.QuizQuestion)
        .filter_by(quiz_id=quiz_id, question_id=data.question_id)
        .first()
    )
    if existing:
        return existing
    qq = models.QuizQuestion(quiz_id=quiz_id, question_id=data.question_id, order=data.order)
    db.add(qq)
    db.commit()
    db.refresh(qq)
    return qq


def get_quiz_questions(db: Session, quiz_id: int):
    qqs = (
        db.query(models.QuizQuestion)
        .filter(models.QuizQuestion.quiz_id == quiz_id)
        .order_by(models.QuizQuestion.order)
        .all()
    )
    return [qq.question for qq in qqs]


# ── Attempts ──────────────────────────────────────────────────────────────────

def start_attempt(db: Session, quiz_id: int, student_id: int):
    attempt = models.Attempt(student_id=student_id, quiz_id=quiz_id)
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return attempt


def get_attempt(db: Session, attempt_id: int):
    return db.query(models.Attempt).filter(models.Attempt.id == attempt_id).first()


def submit_attempt(db: Session, attempt_id: int, data: schemas.SubmitAttempt):
    attempt = get_attempt(db, attempt_id)
    if not attempt or attempt.is_submitted:
        return None

    # Persist each answer
    for ans in data.answers:
        answer = models.Answer(
            attempt_id=attempt_id,
            question_id=ans.question_id,
            selected_option_id=ans.selected_option_id,
        )
        db.add(answer)

    attempt.is_submitted = True
    attempt.submitted_at = datetime.utcnow()
    db.commit()
    db.refresh(attempt)
    return attempt


# ── Score calculation ─────────────────────────────────────────────────────────

def calculate_result(db: Session, attempt: models.Attempt) -> models.Result:
    answers = db.query(models.Answer).filter(models.Answer.attempt_id == attempt.id).all()

    score = 0.0
    total_marks = 0

    for answer in answers:
        question = get_question(db, answer.question_id)
        if not question:
            continue
        total_marks += question.marks
        if answer.selected_option_id:
            option = db.query(models.Option).filter(
                models.Option.id == answer.selected_option_id
            ).first()
            if option and option.is_correct:
                score += question.marks

    percentage = (score / total_marks * 100) if total_marks > 0 else 0.0

    result = models.Result(
        attempt_id=attempt.id,
        student_id=attempt.student_id,
        quiz_id=attempt.quiz_id,
        score=score,
        total_marks=total_marks,
        percentage=round(percentage, 2),
        passed=percentage >= 50.0,
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


# ── Results ───────────────────────────────────────────────────────────────────

def get_results_for_user(db: Session, user_id: int):
    return db.query(models.Result).filter(models.Result.student_id == user_id).all()


def get_leaderboard(db: Session, limit: int = 10):
    rows = (
        db.query(
            models.User.username,
            models.Quiz.title.label("quiz_title"),
            models.Result.score,
            models.Result.total_marks,
            models.Result.percentage,
        )
        .join(models.Result, models.Result.student_id == models.User.id)
        .join(models.Quiz, models.Quiz.id == models.Result.quiz_id)
        .order_by(models.Result.percentage.desc())
        .limit(limit)
        .all()
    )
    return [
        schemas.LeaderboardEntry(
            username=r.username,
            quiz_title=r.quiz_title,
            score=r.score,
            total_marks=r.total_marks,
            percentage=r.percentage,
        )
        for r in rows
    ]
