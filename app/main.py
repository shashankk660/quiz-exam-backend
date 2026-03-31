from fastapi import FastAPI
from app.database import Base, engine
from app.routes import auth, quizzes, questions, attempts

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Quiz & Exam Backend Platform",
    description="Backend system for online quizzes — instructors create, students attempt.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(quizzes.router)
app.include_router(questions.router)
app.include_router(attempts.router)


@app.get("/", tags=["Health"])
def root():
    return {"message": "Quiz Exam Backend is running 🎓"}
