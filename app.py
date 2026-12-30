from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = 'student-management-demo-key'
DB_PATH = Path(__file__).with_name('students.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    with get_db() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            department TEXT NOT NULL,
            semester INTEGER NOT NULL CHECK(semester BETWEEN 1 AND 8),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS courses (
            course_id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_code TEXT NOT NULL UNIQUE,
            course_name TEXT NOT NULL,
            credits INTEGER NOT NULL CHECK(credits BETWEEN 1 AND 6)
        );
        CREATE TABLE IF NOT EXISTS enrollments (
            enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            enrolled_on TEXT NOT NULL DEFAULT CURRENT_DATE,
            UNIQUE(student_id, course_id),
            FOREIGN KEY(student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY(course_id) REFERENCES courses(course_id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS marks (
            mark_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            marks_obtained REAL NOT NULL CHECK(marks_obtained BETWEEN 0 AND 100),
            FOREIGN KEY(student_id, course_id) REFERENCES enrollments(student_id, course_id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            class_date TEXT NOT NULL DEFAULT CURRENT_DATE,
            status TEXT NOT NULL CHECK(status IN ('Present','Absent')),
            FOREIGN KEY(student_id, course_id) REFERENCES enrollments(student_id, course_id) ON DELETE CASCADE
        );
        ''')
        # Seed sample courses only when the table is empty.
        count = db.execute('SELECT COUNT(*) FROM courses').fetchone()[0]
        if count == 0:
            db.executemany('INSERT INTO courses(course_code, course_name, credits) VALUES(?,?,?)', [
                ('CS201', 'Data Structures', 4), ('CS202', 'Database Management Systems', 4),
                ('CS203', 'Operating Systems', 3), ('AI204', 'Introduction to Machine Learning', 4)
            ])


@app.route('/')
def dashboard():
    with get_db() as db:
        stats = {
            'students': db.execute('SELECT COUNT(*) FROM students').fetchone()[0],
            'courses': db.execute('SELECT COUNT(*) FROM courses').fetchone()[0],
            'enrollments': db.execute('SELECT COUNT(*) FROM enrollments').fetchone()[0],
            'attendance': db.execute("SELECT COUNT(*) FROM attendance WHERE status='Present'").fetchone()[0]
        }
        recent = db.execute('SELECT student_id, full_name, email, department, semester FROM students ORDER BY student_id DESC LIMIT 5').fetchall()
    return render_template('dashboard.html', stats=stats, recent=recent)


@app.route('/students', methods=['GET', 'POST'])
def students():
    with get_db() as db:
        if request.method == 'POST':
            name = request.form.get('full_name', '').strip()
            email = request.form.get('email', '').strip().lower()
            department = request.form.get('department', '').strip()
            semester = request.form.get('semester', '1')
            if not name or not email or not department:
                flash('Please fill in all student fields.', 'error')
            else:
                try:
                    db.execute('INSERT INTO students(full_name,email,department,semester) VALUES(?,?,?,?)', (name,email,department,int(semester)))
                    db.commit()
                    flash('Student added successfully.', 'success')
                    return redirect(url_for('students'))
                except (sqlite3.IntegrityError, ValueError):
                    flash('Email must be unique and semester must be between 1 and 8.', 'error')
        q = request.args.get('q', '').strip()
        rows = db.execute('''SELECT * FROM students WHERE full_name LIKE ? OR email LIKE ? OR department LIKE ? ORDER BY student_id DESC''', (f'%{q}%', f'%{q}%', f'%{q}%')).fetchall()
    return render_template('students.html', students=rows, q=q)


@app.route('/students/<int:student_id>/delete', methods=['POST'])
def delete_student(student_id):
    with get_db() as db:
        db.execute('DELETE FROM students WHERE student_id=?', (student_id,))
        db.commit()
    flash('Student and linked records deleted (if present).', 'success')
    return redirect(url_for('students'))


@app.route('/courses', methods=['GET', 'POST'])
def courses():
    with get_db() as db:
        if request.method == 'POST':
            code = request.form.get('course_code', '').strip().upper()
            name = request.form.get('course_name', '').strip()
            try:
                credits = int(request.form.get('credits', '3'))
                db.execute('INSERT INTO courses(course_code,course_name,credits) VALUES(?,?,?)', (code,name,credits))
                db.commit()
                flash('Course added successfully.', 'success')
                return redirect(url_for('courses'))
            except (sqlite3.IntegrityError, ValueError):
                flash('Course code must be unique; credits must be between 1 and 6.', 'error')
        rows = db.execute('SELECT * FROM courses ORDER BY course_code').fetchall()
    return render_template('courses.html', courses=rows)


@app.route('/enrollments', methods=['GET', 'POST'])
def enrollments():
    with get_db() as db:
        if request.method == 'POST':
            try:
                db.execute('INSERT INTO enrollments(student_id,course_id) VALUES(?,?)', (int(request.form['student_id']), int(request.form['course_id'])))
                db.commit()
                flash('Enrollment created successfully.', 'success')
                return redirect(url_for('enrollments'))
            except (sqlite3.IntegrityError, ValueError, KeyError):
                flash('Could not enroll: check the selections or this enrollment may already exist.', 'error')
        people = db.execute('SELECT student_id, full_name FROM students ORDER BY full_name').fetchall()
        course_list = db.execute('SELECT course_id, course_code, course_name FROM courses ORDER BY course_code').fetchall()
        rows = db.execute('''SELECT e.enrollment_id, s.full_name, c.course_code, c.course_name, e.enrolled_on
                             FROM enrollments e JOIN students s ON s.student_id=e.student_id
                             JOIN courses c ON c.course_id=e.course_id ORDER BY e.enrollment_id DESC''').fetchall()
    return render_template('enrollments.html', students=people, courses=course_list, enrollments=rows)


@app.route('/results', methods=['GET', 'POST'])
def results():
    with get_db() as db:
        if request.method == 'POST':
            try:
                db.execute('INSERT INTO marks(student_id,course_id,marks_obtained) VALUES(?,?,?)', (int(request.form['student_id']), int(request.form['course_id']), float(request.form['marks_obtained'])))
                db.commit()
                flash('Marks saved successfully.', 'success')
                return redirect(url_for('results'))
            except (sqlite3.IntegrityError, ValueError, KeyError):
                flash('Could not save marks. Enroll the student in that course first; marks must be 0–100.', 'error')
        people = db.execute('SELECT student_id, full_name FROM students ORDER BY full_name').fetchall()
        course_list = db.execute('SELECT course_id, course_code, course_name FROM courses ORDER BY course_code').fetchall()
        rows = db.execute('''SELECT s.full_name, c.course_code, c.course_name, m.marks_obtained,
                             CASE WHEN m.marks_obtained >= 40 THEN 'Pass' ELSE 'Needs improvement' END AS result
                             FROM marks m JOIN students s ON s.student_id=m.student_id
                             JOIN courses c ON c.course_id=m.course_id ORDER BY m.mark_id DESC''').fetchall()
    return render_template('results.html', students=people, courses=course_list, results=rows)


@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    with get_db() as db:
        if request.method == 'POST':
            try:
                db.execute('INSERT INTO attendance(student_id,course_id,class_date,status) VALUES(?,?,COALESCE(NULLIF(?,\'\'),CURRENT_DATE),?)', (int(request.form['student_id']), int(request.form['course_id']), request.form.get('class_date',''), request.form['status']))
                db.commit()
                flash('Attendance saved successfully.', 'success')
                return redirect(url_for('attendance'))
            except (sqlite3.IntegrityError, ValueError, KeyError):
                flash('Could not save attendance. Enroll the student in that course first.', 'error')
        people = db.execute('SELECT student_id, full_name FROM students ORDER BY full_name').fetchall()
        course_list = db.execute('SELECT course_id, course_code, course_name FROM courses ORDER BY course_code').fetchall()
        rows = db.execute('''SELECT s.full_name, c.course_code, a.class_date, a.status FROM attendance a
                             JOIN students s ON s.student_id=a.student_id JOIN courses c ON c.course_id=a.course_id
                             ORDER BY a.attendance_id DESC LIMIT 100''').fetchall()
    return render_template('attendance.html', students=people, courses=course_list, attendance=rows)


@app.route('/reports')
def reports():
    with get_db() as db:
        dept = db.execute('SELECT department, COUNT(*) AS total FROM students GROUP BY department ORDER BY total DESC').fetchall()
        avg = db.execute('''SELECT c.course_code, c.course_name, ROUND(AVG(m.marks_obtained), 2) AS average_marks
                            FROM courses c LEFT JOIN marks m ON m.course_id=c.course_id
                            GROUP BY c.course_id ORDER BY c.course_code''').fetchall()
        attendance_summary = db.execute('''SELECT c.course_code, c.course_name,
              SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS present_count,
              COUNT(a.attendance_id) AS total_count
              FROM courses c LEFT JOIN attendance a ON a.course_id=c.course_id
              GROUP BY c.course_id ORDER BY c.course_code''').fetchall()
    return render_template('reports.html', departments=dept, averages=avg, attendance_summary=attendance_summary)


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
