from datetime import datetime
from pydantic import BaseModel, Field


class CollegeCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)


class CollegeRead(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class StudentCreate(BaseModel):
    college_id: int
    name: str = Field(..., min_length=2, max_length=255)
    email: str = Field(..., min_length=3, max_length=255)


class StudentRead(BaseModel):
    id: int
    college_id: int
    name: str
    email: str

    class Config:
        from_attributes = True


class EventCreate(BaseModel):
    college_id: int
    title: str
    description: str | None = None
    event_type: str
    start_time: datetime
    end_time: datetime


class EventRead(BaseModel):
    id: int
    college_id: int
    title: str
    description: str | None
    event_type: str
    start_time: datetime
    end_time: datetime

    class Config:
        from_attributes = True


class RegistrationCreate(BaseModel):
    event_id: int
    student_id: int


class AttendanceCreate(BaseModel):
    event_id: int
    student_id: int


class FeedbackCreate(BaseModel):
    event_id: int
    student_id: int
    rating: int = Field(..., ge=1, le=5)
    comment: str | None = None


class ReportEventPopularity(BaseModel):
    event_id: int
    title: str
    registrations: int


class ReportEventAttendance(BaseModel):
    event_id: int
    title: str
    registrations: int
    attendance_count: int
    attendance_percentage: float


class ReportEventFeedback(BaseModel):
    event_id: int
    title: str
    average_rating: float | None
    feedback_count: int


class ReportStudentParticipation(BaseModel):
    student_id: int
    attended_events: int


class ReportActiveStudent(BaseModel):
    student_id: int
    name: str
    attended_events: int

