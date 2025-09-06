-- Total registrations per event (optionally filter by college or type)
SELECT e.id AS event_id, e.title, COUNT(r.id) AS registrations
FROM events e
LEFT JOIN registrations r ON r.event_id = e.id
WHERE (:college_id IS NULL OR e.college_id = :college_id)
  AND (:event_type IS NULL OR e.event_type = :event_type)
GROUP BY e.id
ORDER BY registrations DESC;

-- Attendance summary for a given event
SELECT e.id AS event_id,
       e.title,
       COUNT(DISTINCT r.id) AS registrations,
       COUNT(DISTINCT a.id) AS attendance_count,
       CASE WHEN COUNT(DISTINCT r.id) = 0 THEN 0.0
            ELSE ROUND(COUNT(DISTINCT a.id) * 100.0 / COUNT(DISTINCT r.id), 2) END AS attendance_percentage
FROM events e
LEFT JOIN registrations r ON r.event_id = e.id
LEFT JOIN attendances a ON a.event_id = e.id
WHERE e.id = :event_id
GROUP BY e.id;

-- Average feedback for a given event
SELECT e.id AS event_id,
       e.title,
       ROUND(AVG(f.rating), 2) AS average_rating,
       COUNT(f.id) AS feedback_count
FROM events e
LEFT JOIN feedbacks f ON f.event_id = e.id
WHERE e.id = :event_id
GROUP BY e.id;

-- Student participation report (attended events count)
SELECT s.id AS student_id, s.name, COUNT(a.id) AS attended_events
FROM students s
LEFT JOIN attendances a ON a.student_id = s.id
WHERE (:college_id IS NULL OR s.college_id = :college_id)
GROUP BY s.id
ORDER BY attended_events DESC;

-- Top N most active students for a college
SELECT s.id AS student_id, s.name, COUNT(a.id) AS attended_events
FROM students s
JOIN attendances a ON a.student_id = s.id
WHERE s.college_id = :college_id
GROUP BY s.id
ORDER BY attended_events DESC
LIMIT :limit;

-- Flexible filter by event type for popularity
SELECT e.id AS event_id, e.title, e.event_type, COUNT(r.id) AS registrations
FROM events e
LEFT JOIN registrations r ON r.event_id = e.id
WHERE e.event_type = :event_type
GROUP BY e.id
ORDER BY registrations DESC;