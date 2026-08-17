from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from ..database import get_db
from ..models import User, Exam, Question, ExamAttempt, StudentAnswer
from ..schemas import QuestionStudentResponse, AttemptSubmit, ResultResponse
from ..auth import get_current_user, require_examiner_or_admin, require_admin

router = APIRouter(prefix="/api/attempts", tags=["Attempts"])

def get_total_marks(db: Session, exam_id: int) -> float:
    questions = db.query(Question).filter(Question.exam_id == exam_id).all()
    return sum(q.marks for q in questions) if questions else 0.0

@router.get("/all", response_model=list[ResultResponse])
def get_all_attempts(db: Session = Depends(get_db), current_user: User = Depends(require_examiner_or_admin)):
    attempts = db.query(ExamAttempt).all()
    results = []
    for attempt in attempts:
        user = db.query(User).filter(User.id == attempt.student_id).first()
        results.append(ResultResponse(
            attempt_id=attempt.id,
            exam_id=attempt.exam_id,
            student_id=attempt.student_id,
            student_username=user.username if user else "Unknown",
            score=attempt.score,
            total_marks=get_total_marks(db, attempt.exam_id),
            status=attempt.status,
            start_time=attempt.start_time,
            end_time=attempt.end_time
        ))
    return results

@router.delete("/all", status_code=status.HTTP_204_NO_CONTENT)
def delete_all_attempts(db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    db.query(StudentAnswer).delete()
    db.query(ExamAttempt).delete()
    db.commit()
    return None

@router.get("/my_history", response_model=list[ResultResponse])
def get_my_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    attempts = db.query(ExamAttempt).filter(ExamAttempt.student_id == current_user.id).all()
    results = []
    for attempt in attempts:
        results.append(ResultResponse(
            attempt_id=attempt.id,
            exam_id=attempt.exam_id,
            student_id=attempt.student_id,
            score=attempt.score,
            total_marks=get_total_marks(db, attempt.exam_id),
            status=attempt.status,
            start_time=attempt.start_time,
            end_time=attempt.end_time
        ))
    return results


@router.post("/start/{exam_id}", response_model=ResultResponse)
def start_attempt(exam_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
        
    existing = db.query(ExamAttempt).filter(ExamAttempt.student_id == current_user.id, ExamAttempt.exam_id == exam_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="You have already attempted this exam.")
        
    attempt = ExamAttempt(
        student_id=current_user.id,
        exam_id=exam_id,
        status='in_progress',
        start_time=datetime.utcnow()
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    
    return ResultResponse(
        attempt_id=attempt.id,
        exam_id=attempt.exam_id,
        student_id=attempt.student_id,
        score=attempt.score,
        total_marks=get_total_marks(db, attempt.exam_id),
        status=attempt.status,
        start_time=attempt.start_time,
        end_time=attempt.end_time
    )

@router.get("/{attempt_id}/questions", response_model=list[QuestionStudentResponse])
def get_attempt_questions(attempt_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    attempt = db.query(ExamAttempt).filter(ExamAttempt.id == attempt_id).first()
    if not attempt or attempt.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Attempt not found")
        
    questions = db.query(Question).filter(Question.exam_id == attempt.exam_id).all()
    return questions

@router.post("/{attempt_id}/submit", response_model=ResultResponse)
def submit_attempt(attempt_id: int, submission: AttemptSubmit, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    attempt = db.query(ExamAttempt).filter(ExamAttempt.id == attempt_id).first()
    if not attempt or attempt.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Attempt not found")
        
    if attempt.status != 'in_progress':
        raise HTTPException(status_code=400, detail="Attempt already completed")
        
    questions = db.query(Question).filter(Question.exam_id == attempt.exam_id).all()
    question_dict = {q.id: q for q in questions}
    
    total_score = 0.0
    for answer_data in submission.answers:
        q = question_dict.get(answer_data.question_id)
        if q:
            student_ans = StudentAnswer(
                attempt_id=attempt_id,
                question_id=q.id,
                selected_option=answer_data.selected_option
            )
            db.add(student_ans)
            if q.correct_option == answer_data.selected_option:
                total_score += q.marks
                
    attempt.status = 'completed'
    attempt.end_time = datetime.utcnow()
    attempt.score = total_score
    
    db.commit()
    db.refresh(attempt)
    
    return ResultResponse(
        attempt_id=attempt.id,
        exam_id=attempt.exam_id,
        student_id=attempt.student_id,
        score=attempt.score,
        total_marks=get_total_marks(db, attempt.exam_id),
        status=attempt.status,
        start_time=attempt.start_time,
        end_time=attempt.end_time
    )

@router.get("/{attempt_id}/result", response_model=ResultResponse)
def get_attempt_result(attempt_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    attempt = db.query(ExamAttempt).filter(ExamAttempt.id == attempt_id).first()
    if not attempt or attempt.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Attempt not found")
        
    return ResultResponse(
        attempt_id=attempt.id,
        exam_id=attempt.exam_id,
        student_id=attempt.student_id,
        score=attempt.score,
        total_marks=get_total_marks(db, attempt.exam_id),
        status=attempt.status,
        start_time=attempt.start_time,
        end_time=attempt.end_time
    )
