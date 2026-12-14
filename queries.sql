-- 1. Full enrollment register
SELECT e.id, s.roll_no, s.name, c.code, c.title, c.credits
FROM enrollments e
JOIN students s ON s.id = e.student_id
JOIN courses c ON c.id = e.course_id
ORDER BY s.roll_no, c.code;

-- 2. Course sizes including empty courses
SELECT * FROM course_totals ORDER BY enrolled DESC, code;

-- 3. Student workload
SELECT s.roll_no, s.name, COUNT(e.id) AS courses, COALESCE(SUM(c.credits),0) AS credits
FROM students s
LEFT JOIN enrollments e ON s.id = e.student_id
LEFT JOIN courses c ON c.id = e.course_id
GROUP BY s.id, s.roll_no, s.name
ORDER BY s.roll_no;

-- 4. Students without an enrollment
SELECT roll_no, name FROM students s
WHERE NOT EXISTS (SELECT 1 FROM enrollments WHERE student_id = s.id);

-- 5. Students taking multiple courses
SELECT s.roll_no, COUNT(*) AS courses
FROM students s JOIN enrollments e ON s.id = e.student_id
GROUP BY s.id, s.roll_no HAVING COUNT(*) >= 2;
