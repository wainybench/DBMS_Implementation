PRAGMA foreign_keys = ON;
BEGIN;
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    roll_no TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK(length(trim(roll_no)) > 0),
    name TEXT NOT NULL CHECK(length(trim(name)) > 0)
) STRICT;

CREATE TABLE courses (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK(length(trim(code)) > 0),
    title TEXT NOT NULL CHECK(length(trim(title)) > 0),
    credits INTEGER NOT NULL CHECK(credits BETWEEN 1 AND 6)
) STRICT;

CREATE TABLE enrollments (
    id INTEGER PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
    UNIQUE(student_id, course_id)
) STRICT;

CREATE VIEW course_totals AS
SELECT c.id, c.code, c.title, c.credits, COUNT(e.id) AS enrolled
FROM courses c LEFT JOIN enrollments e ON c.id = e.course_id
GROUP BY c.id, c.code, c.title, c.credits;
COMMIT;
