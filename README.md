Campus Event Reporting Prototype (FastAPI + SQLite)

Important: Please edit this README in your own words before submission. Replace all TODOs with your personal understanding and notes.

Overview
- TODO: In your own words, describe the problem and your solution approach.
- TODO: Summarize assumptions and key design decisions you made.

Getting Started
1) Requirements
- Python 3.11+

2) Install
```bash
pip install -r requirements.txt
```

3) Seed sample data
```bash
python scripts/seed.py
```

4) Run server
```bash
bash run.sh
```

5) Open API docs
- Swagger UI: http://localhost:8000/docs

API Highlights
- Colleges: POST /colleges, GET /colleges
- Students: POST /students, GET /students?college_id=
- Events: POST /events, GET /events?college_id=&event_type=
- Registration: POST /register
- Attendance: POST /attendance/checkin
- Feedback: POST /feedback

Reports
- Popularity: GET /reports/event-popularity?college_id=&event_type=
- Event Attendance: GET /reports/event-attendance?event_id=
- Event Feedback: GET /reports/event-feedback?event_id=
- Student Participation: GET /reports/student-participation?student_id=
- Top Active Students: GET /reports/top-active-students?college_id=&limit=

Project Structure
```
app/
  main.py
  database.py
  models.py
  schemas.py
  routers/
    api.py
scripts/
  seed.py
docs/
  DESIGN.md
  SQL_QUERIES.sql
AI_LOGS/
  README.md
```

Notes for Evaluators
- TODO: Explain where you used AI assistance and what you changed.
- TODO: Mention any deviations from AI suggestions and why.
- TODO: Outline limitations and next steps you would take with more time.
