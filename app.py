from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret_key"

# ---------------------------
# Initialize Database
# ---------------------------
def init_db():
    conn = sqlite3.connect('lms.db')
    c = conn.cursor()

    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')

    # Courses table
    c.execute('''
        CREATE TABLE IF NOT EXISTS courses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT
        )
    ''')

    # Enrollment table
    c.execute('''
        CREATE TABLE IF NOT EXISTS enrollments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            course_id INTEGER
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ---------------------------
# Home
# ---------------------------
@app.route('/')
def home():
    return render_template("home.html")

# ---------------------------
# Register
# ---------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('lms.db')
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                      (username, password))
            conn.commit()
        except:
            conn.close()
            return "Username already exists!"

        conn.close()
        return redirect('/login')

    return render_template("register.html")

# ---------------------------
# Login
# ---------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('lms.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?",
                  (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['username'] = username

            if username == "admin":
                return redirect('/admin')
            else:
                return redirect('/dashboard')
        else:
            return "Invalid Credentials"

    return render_template("login.html")


# ---------------------------
# Dashboard
# ---------------------------
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/login')

    conn = sqlite3.connect('lms.db')
    c = conn.cursor()
    c.execute("SELECT * FROM courses")
    courses = c.fetchall()
    conn.close()

    return render_template("dashboard.html", courses=courses)

# ---------------------------
# Enroll in Course
# ---------------------------
@app.route('/enroll/<int:course_id>')
def enroll(course_id):
    if 'username' not in session:
        return redirect('/login')

    username = session['username']

    conn = sqlite3.connect('lms.db')
    c = conn.cursor()

    # Prevent duplicate enrollment
    c.execute("SELECT * FROM enrollments WHERE username=? AND course_id=?",
              (username, course_id))
    existing = c.fetchone()

    if not existing:
        c.execute("INSERT INTO enrollments (username, course_id) VALUES (?, ?)",
                  (username, course_id))
        conn.commit()

    conn.close()
    return redirect('/mycourses')

# ---------------------------
# My Courses
# ---------------------------
@app.route('/mycourses')
def mycourses():
    if 'username' not in session:
        return redirect('/login')

    username = session['username']

    conn = sqlite3.connect('lms.db')
    c = conn.cursor()

    c.execute('''
        SELECT courses.title, courses.description
        FROM courses
        JOIN enrollments ON courses.id = enrollments.course_id
        WHERE enrollments.username=?
    ''', (username,))

    enrolled_courses = c.fetchall()
    conn.close()

    return render_template("mycourses.html", courses=enrolled_courses)

# ---------------------------
# Admin Panel
# ---------------------------
@app.route('/admin')
def admin():
    if 'username' not in session or session['username'] != "admin":
        return redirect('/login')

    return render_template("admin.html")


# ---------------------------
# Add Course (Admin)
# ---------------------------
@app.route('/add_course', methods=['POST'])
def add_course():
    title = request.form['title']
    description = request.form['description']

    conn = sqlite3.connect('lms.db')
    c = conn.cursor()
    c.execute("INSERT INTO courses (title, description) VALUES (?, ?)",
              (title, description))
    conn.commit()
    conn.close()

    return redirect('/admin')

# ---------------------------
# Logout
# ---------------------------
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect('/')

# ---------------------------
# Run App
# ---------------------------
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

