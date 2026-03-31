from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud, schemas
from app.auth_utils import get_current_user, require_role

router = APIRouter(tags=["Attempts & Results"])


# ── Submit attempt ────────────────────────────────────────────────────────────

@router.post("/attempts/{attempt_id}/submit", response_model=schemas.ResultOut)
def submit_attempt(
    attempt_id: int,
    data: schemas.SubmitAttempt,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    attempt = crud.get_attempt(db, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found")
    if attempt.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your attempt")
    if attempt.is_submitted:
        raise HTTPException(status_code=400, detail="Already submitted")

    attempt = crud.submit_attempt(db, attempt_id, data)
    result = crud.calculate_result(db, attempt)
    return result


# ── Result history ────────────────────────────────────────────────────────────

@router.get("/results/{user_id}", response_model=List[schemas.ResultOut])
def get_user_results(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Students can only view their own results; admin/instructor can view any
    if current_user.role == "student" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    return crud.get_results_for_user(db, user_id)


# ── Leaderboard ───────────────────────────────────────────────────────────────

@router.get("/leaderboard", response_model=List[schemas.LeaderboardEntry])
def leaderboard(
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    return crud.get_leaderboard(db)
