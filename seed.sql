PRAGMA foreign_keys = ON;
BEGIN;
INSERT INTO students (id, roll_no, name) VALUES
(1,'24CS001','Ananya Rao'), (2,'24CS002','Arjun Menon'),
(3,'24CS003','Ishita Sen'), (4,'24CS004','Kabir Shah'),
(5,'24CS005','Meera Nair'), (6,'24CS006','Rohan Das');

INSERT INTO courses (id, code, title, credits) VALUES
(1,'CS501','Database Management Systems',4),
(2,'CS502','Computer Networks',4),
(3,'CS503','Software Engineering',3),
(4,'CS504','Database Systems Lab',2),
(5,'CS505','Machine Learning',3);

INSERT INTO enrollments (student_id, course_id) VALUES
(1,1),(1,4),(2,1),(2,2),(3,2),(3,3),(4,1),(4,3),(5,4);
COMMIT;
