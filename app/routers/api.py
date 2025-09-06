from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import Base, engine, get_db
from ..models import Attendance, College, Event, Feedback, Registration, Student
from ..schemas import (
    AttendanceCreate,
    CollegeCreate,
    CollegeRead,
    EventCreate,
    EventRead,
    FeedbackCreate,
    RegistrationCreate,
    ReportActiveStudent,
    ReportEventAttendance,
    ReportEventFeedback,
    ReportEventPopularity,
    ReportStudentParticipation,
    StudentCreate,
    StudentRead,
)


router = APIRouter()


@router.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


# Colleges
@router.post("/colleges", response_model=CollegeRead)
def create_college(payload: CollegeCreate, db: Session = Depends(get_db)):
    college = College(name=payload.name)
    db.add(college)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="College already exists")
    db.refresh(college)
    return college


@router.get("/colleges", response_model=List[CollegeRead])
def list_colleges(db: Session = Depends(get_db)):
    return db.execute(select(College)).scalars().all()


# Students
@router.post("/students", response_model=StudentRead)
def create_student(payload: StudentCreate, db: Session = Depends(get_db)):
    if not db.get(College, payload.college_id):
        raise HTTPException(status_code=404, detail="College not found")
    student = Student(college_id=payload.college_id, name=payload.name, email=payload.email)
    db.add(student)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Email already exists")
    db.refresh(student)
    return student


@router.get("/students", response_model=List[StudentRead])
def list_students(college_id: int | None = None, db: Session = Depends(get_db)):
    stmt = select(Student)
    if college_id is not None:
        stmt = stmt.where(Student.college_id == college_id)
    return db.execute(stmt).scalars().all()


# Events
@router.post("/events", response_model=EventRead)
def create_event(payload: EventCreate, db: Session = Depends(get_db)):
    if not db.get(College, payload.college_id):
        raise HTTPException(status_code=404, detail="College not found")
    if payload.end_time <= payload.start_time:
        raise HTTPException(status_code=400, detail="end_time must be after start_time")
    event = Event(
        college_id=payload.college_id,
        title=payload.title,
        description=payload.description,
        event_type=payload.event_type,
        start_time=payload.start_time,
        end_time=payload.end_time,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@router.get("/events", response_model=List[EventRead])
def list_events(
    college_id: int | None = None,
    event_type: str | None = Query(default=None, description="Filter by event type"),
    db: Session = Depends(get_db),
):
    stmt = select(Event)
    if college_id is not None:
        stmt = stmt.where(Event.college_id == college_id)
    if event_type is not None:
        stmt = stmt.where(Event.event_type == event_type)
    stmt = stmt.order_by(Event.start_time.desc())
    return db.execute(stmt).scalars().all()


# Registration
@router.post("/register")
def register_student(payload: RegistrationCreate, db: Session = Depends(get_db)):
    event = db.get(Event, payload.event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    student = db.get(Student, payload.student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if student.college_id != event.college_id:
        raise HTTPException(status_code=400, detail="Student and event belong to different colleges")
    registration = Registration(event_id=payload.event_id, student_id=payload.student_id)
    db.add(registration)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Student already registered for this event")
    return {"status": "registered"}


# Attendance
@router.post("/attendance/checkin")
def checkin_student(payload: AttendanceCreate, db: Session = Depends(get_db)):
    event = db.get(Event, payload.event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if not db.execute(
        select(Registration).where(
            Registration.event_id == payload.event_id,
            Registration.student_id == payload.student_id,
        )
    ).first():
        raise HTTPException(status_code=400, detail="Student is not registered for this event")

    attendance = Attendance(event_id=payload.event_id, student_id=payload.student_id)
    db.add(attendance)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Attendance already marked for this student")
    return {"status": "checked_in"}


# Feedback
@router.post("/feedback")
def submit_feedback(payload: FeedbackCreate, db: Session = Depends(get_db)):
    event = db.get(Event, payload.event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if not db.execute(
        select(Attendance).where(
            Attendance.event_id == payload.event_id,
            Attendance.student_id == payload.student_id,
        )
    ).first():
        raise HTTPException(status_code=400, detail="Feedback allowed only for attendees")
    feedback = Feedback(
        event_id=payload.event_id,
        student_id=payload.student_id,
        rating=payload.rating,
        comment=payload.comment,
    )
    db.add(feedback)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Feedback already submitted by this student")
    return {"status": "feedback_submitted"}


# Reports
@router.get("/reports/event-popularity", response_model=List[ReportEventPopularity])
def report_event_popularity(
    college_id: int | None = None,
    event_type: str | None = None,
    db: Session = Depends(get_db),
):
    stmt = (
        select(
            Event.id.label("event_id"),
            Event.title,
            func.count(Registration.id).label("registrations"),
        )
        .select_from(Event)
        .join(Registration, Registration.event_id == Event.id, isouter=True)
        .group_by(Event.id)
        .order_by(func.count(Registration.id).desc())
    )
    if college_id is not None:
        stmt = stmt.where(Event.college_id == college_id)
    if event_type is not None:
        stmt = stmt.where(Event.event_type == event_type)
    rows = db.execute(stmt).all()
    return [
        ReportEventPopularity(event_id=row.event_id, title=row.title, registrations=row.registrations)
        for row in rows
    ]


@router.get("/reports/event-attendance", response_model=ReportEventAttendance)
def report_event_attendance(event_id: int, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    registrations_count = db.execute(
        select(func.count(Registration.id)).where(Registration.event_id == event_id)
    ).scalar_one()
    attendance_count = db.execute(
        select(func.count(Attendance.id)).where(Attendance.event_id == event_id)
    ).scalar_one()
    percentage = float(attendance_count) / registrations_count * 100.0 if registrations_count else 0.0
    return ReportEventAttendance(
        event_id=event.id,
        title=event.title,
        registrations=registrations_count,
        attendance_count=attendance_count,
        attendance_percentage=round(percentage, 2),
    )


@router.get("/reports/event-feedback", response_model=ReportEventFeedback)
def report_event_feedback(event_id: int, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    avg_rating = db.execute(
        select(func.avg(Feedback.rating)).where(Feedback.event_id == event_id)
    ).scalar()
    feedback_count = db.execute(
        select(func.count(Feedback.id)).where(Feedback.event_id == event_id)
    ).scalar_one()
    return ReportEventFeedback(
        event_id=event.id,
        title=event.title,
        average_rating=float(avg_rating) if avg_rating is not None else None,
        feedback_count=feedback_count,
    )


@router.get("/reports/student-participation", response_model=ReportStudentParticipation)
def report_student_participation(student_id: int, db: Session = Depends(get_db)):
    attended = db.execute(
        select(func.count(Attendance.id)).where(Attendance.student_id == student_id)
    ).scalar_one()
    return ReportStudentParticipation(student_id=student_id, attended_events=attended)


@router.get("/reports/top-active-students", response_model=List[ReportActiveStudent])
def report_top_active_students(
    college_id: int,
    limit: int = Query(default=3, ge=1, le=50),
    db: Session = Depends(get_db),
):
    stmt = (
        select(
            Student.id.label("student_id"),
            Student.name,
            func.count(Attendance.id).label("attended_events"),
        )
        .join(Attendance, Attendance.student_id == Student.id)
        .where(Student.college_id == college_id)
        .group_by(Student.id)
        .order_by(func.count(Attendance.id).desc())
        .limit(limit)
    )
    rows = db.execute(stmt).all()
    return [
        ReportActiveStudent(student_id=row.student_id, name=row.name, attended_events=row.attended_events)
        for row in rows
    ]

