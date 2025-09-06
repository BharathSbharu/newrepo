# Campus Event Reporting – Design Document

## Scope
Core flows for event creation, student registration, attendance, feedback, and reporting.

## Assumptions
- Each student belongs to exactly one college; email is globally unique.
- Event IDs are globally unique; events are scoped to a college via `college_id`.
- Feedback allowed only for attendees; one feedback per student per event.
- Duplicate registration/attendance prevented via unique constraints.
- Scale: ~50 colleges, ~500 students each, ~20 events/semester. SQLite is sufficient for prototype.

## Data Model (ER Overview)
Entities: College (1)–(N) Students, College (1)–(N) Events; Event ↔ Student via Registration; Attendance, Feedback are event-student relations.

Tables: `colleges`, `students`, `events`, `registrations`, `attendances`, `feedbacks`.

## API Design (FastAPI)
- POST `/colleges`, GET `/colleges`
- POST `/students`, GET `/students?college_id=`
- POST `/events`, GET `/events?college_id=&event_type=`
- POST `/register`
- POST `/attendance/checkin`
- POST `/feedback`

Reports
- GET `/reports/event-popularity?college_id=&event_type=`
- GET `/reports/event-attendance?event_id=`
- GET `/reports/event-feedback?event_id=`
- GET `/reports/student-participation?student_id=`
- GET `/reports/top-active-students?college_id=&limit=`

## Workflows
- Registration: Student → POST `/register` → row in `registrations`.
- Attendance: Check-in → POST `/attendance/checkin` (requires registration).
- Feedback: POST `/feedback` (requires attendance).
- Reporting: Aggregate queries over the above tables.

## Edge Cases
- Duplicate registration/attendance/feedback rejected with 400.
- Cross-college registration blocked.
- Invalid event time range rejected.
- Missing events/students return 404.

## Future Considerations
- Auth, roles, pagination, soft-deletes, time windows, QR check-in, deduping by college email domain, migrations.