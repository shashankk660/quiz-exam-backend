from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ── Auth ──────────────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: Optional[str] = "student"


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str


# ── Options ───────────────────────────────────────────────────────────────────

class OptionCreate(BaseModel):
    text: str
    is_correct: bool = False


class OptionOut(BaseModel):
    id: int
    text: str
    is_correct: bool

    model_config = {"from_attributes": True}


class OptionPublic(BaseModel):
    """Option shown to students — no is_correct field."""
    id: int
    text: str

    model_config = {"from_attributes": True}


# ── Questions ─────────────────────────────────────────────────────────────────

class QuestionCreate(BaseModel):
    text: str
    question_type: Optional[str] = "mcq"
    marks: Optional[int] = 1
    options: List[OptionCreate]


class QuestionOut(BaseModel):
    id: int
    text: str
    question_type: str
    marks: int
    options: List[OptionOut]

    model_config = {"from_attributes": True}


class QuestionPublic(BaseModel):
    """Question shown to students during attempt."""
    id: int
    text: str
    question_type: str
    marks: int
    options: List[OptionPublic]

    model_config = {"from_attributes": True}


# ── Quizzes ───────────────────────────────────────────────────────────────────

class QuizCreate(BaseModel):
    title: str
    description: Optional[str] = None
    time_limit_minutes: Optional[int] = 30


class QuizUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    time_limit_minutes: Optional[int] = None
    is_published: Optional[bool] = None


class QuizOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    is_published: bool
    time_limit_minutes: int
    creator_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Quiz ↔ Question linking ───────────────────────────────────────────────────

class AddQuestionToQuiz(BaseModel):
    question_id: int
    order: Optional[int] = 0


# ── Attempts ──────────────────────────────────────────────────────────────────

class AttemptOut(BaseModel):
    id: int
    student_id: int
    quiz_id: int
    started_at: datetime
    is_submitted: bool

    model_config = {"from_attributes": True}


class AnswerSubmit(BaseModel):
    question_id: int
    selected_option_id: int


class SubmitAttempt(BaseModel):
    answers: List[AnswerSubmit]


# ── Results ───────────────────────────────────────────────────────────────────

class ResultOut(BaseModel):
    id: int
    attempt_id: int
    student_id: int
    quiz_id: int
    score: float
    total_marks: int
    percentage: float
    passed: bool
    calculated_at: datetime

    model_config = {"from_attributes": True}


class LeaderboardEntry(BaseModel):
    username: str
    quiz_title: str
    score: float
    total_marks: int
    percentage: float
