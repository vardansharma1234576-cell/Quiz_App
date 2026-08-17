from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Exam, ExamAttempt
from ..auth import require_admin

router = APIRouter(prefix="/api/stats", tags=["Stats"])

@router.get("")
def get_stats(db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    users_count = db.query(User).count()
    exams_count = db.query(Exam).count()
    attempts_count = db.query(ExamAttempt).count()
    return {
        "users": users_count,
        "exams": exams_count,
        "attempts": attempts_count
    }
