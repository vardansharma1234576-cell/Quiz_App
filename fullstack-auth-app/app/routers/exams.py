from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Exam, Question, ExamAttempt, StudentAnswer
from ..schemas import ExamCreate, ExamResponse, QuestionCreate, QuestionResponse
from ..auth import get_current_user, require_examiner_or_admin

router = APIRouter(prefix="/api/exams", tags=["Exams"])

@router.post("", response_model=ExamResponse, status_code=status.HTTP_201_CREATED)
def create_exam(exam: ExamCreate, db: Session = Depends(get_db), current_user: User = Depends(require_examiner_or_admin)):
    db_exam = Exam(**exam.model_dump(), creator_id=current_user.id)
    db.add(db_exam)
    db.commit()
    db.refresh(db_exam)
    return db_exam

@router.get("", response_model=list[ExamResponse])
def list_exams(db: Session = Depends(get_db)):
    return db.query(Exam).all()

@router.post("/{exam_id}/questions", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
def add_question(exam_id: int, question: QuestionCreate, db: Session = Depends(get_db), current_user: User = Depends(require_examiner_or_admin)):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    question_count = db.query(Question).filter(Question.exam_id == exam_id).count()
    if question_count >= 10:
        raise HTTPException(status_code=400, detail="Exam already has 10 questions")
        
    db_question = Question(**question.model_dump(), exam_id=exam_id)
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question

@router.put("/{exam_id}", response_model=ExamResponse)
def update_exam(exam_id: int, exam_update: ExamCreate, db: Session = Depends(get_db), current_user: User = Depends(require_examiner_or_admin)):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    if current_user.role != 'admin' and exam.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to edit this exam")
    
    exam.title = exam_update.title
    exam.description = exam_update.description
    exam.time_limit_minutes = exam_update.time_limit_minutes
    db.commit()
    db.refresh(exam)
    return exam

@router.delete("/{exam_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exam(exam_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_examiner_or_admin)):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    if current_user.role != 'admin' and exam.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this exam")
    
    # Delete associated student answers first
    db.execute(StudentAnswer.__table__.delete().where(
        StudentAnswer.attempt_id.in_(
            db.query(ExamAttempt.id).filter(ExamAttempt.exam_id == exam_id)
        )
    ))
    
    # Delete associated attempts
    db.query(ExamAttempt).filter(ExamAttempt.exam_id == exam_id).delete(synchronize_session=False)
    
    # Delete associated questions
    db.query(Question).filter(Question.exam_id == exam_id).delete(synchronize_session=False)

    db.delete(exam)
    db.commit()
    return None

@router.get("/{exam_id}/questions_full", response_model=list[QuestionResponse])
def get_exam_questions_full(exam_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_examiner_or_admin)):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    if current_user.role != 'admin' and exam.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view full questions for this exam")
    
    questions = db.query(Question).filter(Question.exam_id == exam_id).all()
    return questions

@router.put("/questions/{question_id}", response_model=QuestionResponse)
def update_question(question_id: int, question_update: QuestionCreate, db: Session = Depends(get_db), current_user: User = Depends(require_examiner_or_admin)):
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    exam = db.query(Exam).filter(Exam.id == question.exam_id).first()
    if current_user.role != 'admin' and exam.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to edit this question")
        
    for key, value in question_update.model_dump().items():
        setattr(question, key, value)
        
    db.commit()
    db.refresh(question)
    return question

@router.delete("/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(question_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_examiner_or_admin)):
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
        
    exam = db.query(Exam).filter(Exam.id == question.exam_id).first()
    if current_user.role != 'admin' and exam.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this question")
        
    db.delete(question)
    db.commit()
    return None

