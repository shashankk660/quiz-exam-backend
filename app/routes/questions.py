from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud, schemas
from app.auth_utils import get_current_user, require_role

router = APIRouter(prefix="/questions", tags=["Questions"])


@router.post("", response_model=schemas.QuestionOut, status_code=201)
def create_question(
    data: schemas.QuestionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("instructor", "admin")),
):
    if len(data.options) < 2:
        raise HTTPException(status_code=400, detail="At least 2 options required")
    correct_count = sum(1 for o in data.options if o.is_correct)
    if correct_count == 0:
        raise HTTPException(status_code=400, detail="At least one option must be correct")
    return crud.create_question(db, data, creator_id=current_user.id)


@router.get("", response_model=List[schemas.QuestionOut])
def list_questions(
    db: Session = Depends(get_db),
    _=Depends(require_role("instructor", "admin")),
):
    return crud.get_all_questions(db)


@router.get("/{question_id}", response_model=schemas.QuestionOut)
def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_role("instructor", "admin")),
):
    q = crud.get_question(db, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return q
