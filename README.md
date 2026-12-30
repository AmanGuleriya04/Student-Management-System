<<<<<<< HEAD
# Student Management System — DBMS PBL

A working mini web application to demonstrate relational database concepts: tables, primary keys, foreign keys, constraints, joins, aggregate queries, and CRUD operations.

## Requirements
- Python 3.10 or newer
- VS Code (recommended)

## Run on Windows
1. Extract this folder.
2. Open the folder in VS Code.
3. Open Terminal → New Terminal.
4. Run:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```
5. Open http://127.0.0.1:5000 in your browser.
6. Stop the server with `Ctrl+C` in the terminal.

The app creates `students.db` automatically and seeds four example courses. It does not modify Windows or require a separate database server.

## Features
- Dashboard with counts and recently added students
- Student create/list/search/delete
- Course create/list
- Student-course enrollment (prevents duplicate enrollment)
- Marks entry and pass/improvement status (pass threshold is 40/100 for demonstration)
- Attendance entry (Present/Absent)
- Reports: students by department, average marks by course, attendance totals

## Database tables
- `students`: student identity and academic details
- `courses`: course catalogue
- `enrollments`: junction table resolving the many-to-many student/course relationship
- `marks`: marks for a student's enrolled course
- `attendance`: attendance records for an enrolled course

## Relationship overview
`students 1 ──< enrollments >── 1 courses`

`enrollments 1 ──< marks`

`enrollments 1 ──< attendance`

## DBMS concepts demonstrated
- **Primary key:** uniquely identifies each record.
- **Foreign key:** links enrollment, marks and attendance to valid records.
- **UNIQUE:** prevents duplicate student emails, course codes and student/course enrollments.
- **CHECK constraints:** validate semesters, credits, marks and attendance status.
- **JOIN:** combines student, course, marks and attendance data for screens/reports.
- **Aggregate functions:** `COUNT`, `AVG`, `SUM` and `GROUP BY` power reports.
- **CRUD:** create, read, update (via appending marks / adding records; student edit can be added as an extension), and delete.

## Example SQL queries for viva
```sql
-- All students
SELECT * FROM students;

-- Students with their enrolled courses
SELECT s.full_name, c.course_code, c.course_name
FROM enrollments e
JOIN students s ON s.student_id = e.student_id
JOIN courses c ON c.course_id = e.course_id;

-- Average marks per course
SELECT c.course_name, ROUND(AVG(m.marks_obtained), 2) AS average_marks
FROM courses c LEFT JOIN marks m ON m.course_id = c.course_id
GROUP BY c.course_id;

-- Count students by department
SELECT department, COUNT(*) AS total
FROM students GROUP BY department;
```

## Notes
This is a classroom/demo project, not a production student information system. It uses SQLite to make setup fast; SQLite is a relational DBMS. If your faculty specifically requires MySQL, the schema and queries can be adapted to MySQL.
=======
# Student-Management-System
A web-based Student Management System built using Python Flask and SQLite, featuring student and course management, enrollments, marks tracking, attendance management, and academic reports. Demonstrates core DBMS concepts including relational database design, SQL queries, primary and foreign keys, constraints, JOINs, and aggregate functions.
>>>>>>> 7d355a91fd584ce168a041fc83e692367d710330
