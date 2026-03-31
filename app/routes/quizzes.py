from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud, schemas
from app.auth_utils import get_current_user, require_role

router = APIRouter(prefix="/quizzes", tags=["Quizzes"])


@router.post("", response_model=schemas.QuizOut, status_code=201)
def create_quiz(
    data: schemas.QuizCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("instructor", "admin")),
):
    return crud.create_quiz(db, data, creator_id=current_user.id)


@router.get("", response_model=List[schemas.QuizOut])
def list_quizzes(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return crud.get_all_quizzes(db)


@router.get("/{quiz_id}", response_model=schemas.QuizOut)
def get_quiz(quiz_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    quiz = crud.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz


@router.put("/{quiz_id}", response_model=schemas.QuizOut)
def update_quiz(
    quiz_id: int,
    data: schemas.QuizUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("instructor", "admin")),
):
    quiz = crud.update_quiz(db, quiz_id, data)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz


@router.delete("/{quiz_id}", status_code=204)
def delete_quiz(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("instructor", "admin")),
):
    quiz = crud.delete_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")


# ── Add question to quiz ──────────────────────────────────────────────────────

@router.post("/{quiz_id}/questions", status_code=201)
def add_question_to_quiz(
    quiz_id: int,
    data: schemas.AddQuestionToQuiz,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("instructor", "admin")),
):
    quiz = crud.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    question = crud.get_question(db, data.question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    return crud.add_question_to_quiz(db, quiz_id, data)


@router.get("/{quiz_id}/questions", response_model=List[schemas.QuestionPublic])
def list_quiz_questions(
    quiz_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    quiz = crud.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return crud.get_quiz_questions(db, quiz_id)


# ── Start attempt ─────────────────────────────────────────────────────────────

@router.post("/{quiz_id}/attempt", response_model=schemas.AttemptOut, status_code=201)
def start_attempt(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("student", "admin")),
):
    quiz = crud.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    if not quiz.is_published:
        raise HTTPException(status_code=400, detail="Quiz is not published yet")
    return crud.start_attempt(db, quiz_id, current_user.id)
