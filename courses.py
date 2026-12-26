import hashlib, os, sqlite3
from database import connect

def run(sql, args=()):
    con = connect()
    con.execute("CREATE TABLE IF NOT EXISTS users(user_id TEXT, role TEXT, name TEXT, salt BLOB, pw BLOB, PRIMARY KEY(user_id, role))")
    con.execute("CREATE TABLE IF NOT EXISTS courses(code TEXT PRIMARY KEY, title TEXT, teacher_id TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS enrollments(code TEXT, roll_no TEXT, PRIMARY KEY(code, roll_no))")
    with con:
        rows = con.execute(sql, args).fetchall()
    con.close()
    return rows

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)

def add_user(user_id, role, name, password):
    salt = os.urandom(16)
    try:
        run("INSERT INTO users VALUES(?,?,?,?,?)",
            (user_id, role, name, salt, hash_password(password, salt)))
        return True
    except sqlite3.IntegrityError:
        return False

def check_login(user_id, role, password):
    rows = run("SELECT salt, pw FROM users WHERE user_id=? AND role=?", (user_id, role))
    return bool(rows) and hash_password(password, rows[0][0]) == rows[0][1]

def add_subject(code, title, teacher_id):
    try:
        run("INSERT INTO courses VALUES(?,?,?)", (code, title, teacher_id))
        return True
    except sqlite3.IntegrityError:
        return False

def all_subjects():
    rows = run("SELECT c.code, c.title, u.name FROM courses c JOIN users u "
               "ON u.user_id=c.teacher_id AND u.role='Teacher'")
    return {code: f"{code} - {title} ({teacher})" for code, title, teacher in rows}

def teacher_subjects(teacher_id):
    return dict(run("SELECT code, title FROM courses WHERE teacher_id=?", (teacher_id,)))

def enrolled(code):
    return [r[0] for r in run("SELECT roll_no FROM enrollments WHERE code=?", (code,))]

def student_subjects(roll):
    return [r[0] for r in run("SELECT code FROM enrollments WHERE roll_no=?", (roll,))]

def set_student_subjects(roll, codes):
    run("DELETE FROM enrollments WHERE roll_no=?", (roll,))
    for code in codes:
        run("INSERT INTO enrollments VALUES(?,?)", (code, roll))
        