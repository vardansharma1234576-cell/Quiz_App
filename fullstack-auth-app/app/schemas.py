from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
import re

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password: str = Field(..., min_length=8)
    role: str = "student"

    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        if not re.match(r"[^@]+@[^@]+\.[^@]+", v):
            raise ValueError("Invalid email format")
        return v

class UserLogin(BaseModel):
    username: str
    password: str

class UserRoleUpdate(BaseModel):
    role: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class MessageResponse(BaseModel):
    message: str

class ExamCreate(BaseModel):
    title: str
    description: str | None = None
    time_limit_minutes: int

class ExamResponse(BaseModel):
    id: int
    title: str
    description: str | None
    time_limit_minutes: int
    creator_id: int
    model_config = ConfigDict(from_attributes=True)

class QuestionCreate(BaseModel):
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str
    marks: float

class QuestionResponse(BaseModel):
    id: int
    exam_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str
    marks: float
    model_config = ConfigDict(from_attributes=True)

class QuestionStudentResponse(BaseModel):
    id: int
    exam_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    marks: float
    model_config = ConfigDict(from_attributes=True)

class AnswerSubmit(BaseModel):
    question_id: int
    selected_option: str

class AttemptSubmit(BaseModel):
    answers: list[AnswerSubmit]

class ResultResponse(BaseModel):
    attempt_id: int
    exam_id: int
    student_id: int
    student_username: str | None = None
    score: float | None
    total_marks: float | None = 10.0
    status: str
    start_time: datetime
    end_time: datetime | None
    model_config = ConfigDict(from_attributes=True)
