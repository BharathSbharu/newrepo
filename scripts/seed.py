from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.database import SessionLocal, Base, engine
from app.models import College, Student, Event


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    college = db.query(College).filter(College.name == "Webknot College").first()
    if not college:
        college = College(name="Webknot College")
        db.add(college)
        db.commit()
        db.refresh(college)

    # Students
    students_data = [
        ("Alice Johnson", "alice@example.com"),
        ("Bob Singh", "bob@example.com"),
        ("Charlie Patel", "charlie@example.com"),
        ("Daya Menon", "daya@example.com"),
    ]
    for name, email in students_data:
        if not db.query(Student).filter(Student.email == email).first():
            db.add(Student(college_id=college.id, name=name, email=email))
    db.commit()

    now = datetime.utcnow()
    events_data = [
        ("Intro to FastAPI", "Workshop", now + timedelta(days=1), now + timedelta(days=1, hours=2)),
        ("AI Ethics Talk", "Seminar", now + timedelta(days=2), now + timedelta(days=2, hours=1, minutes=30)),
        ("Autumn Tech Fest", "Fest", now + timedelta(days=10), now + timedelta(days=10, hours=6)),
    ]
    for title, etype, start, end in events_data:
        if not db.query(Event).filter(Event.title == title, Event.college_id == college.id).first():
            db.add(Event(
                college_id=college.id,
                title=title,
                event_type=etype,
                start_time=start,
                end_time=end,
            ))
    db.commit()
    db.close()


if __name__ == "__main__":
    seed()

