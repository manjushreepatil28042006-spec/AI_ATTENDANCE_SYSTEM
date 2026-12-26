import os, sqlite3
import numpy as np

DB = "database/attendance.db"

def connect():
    os.makedirs("database", exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS students(roll_no TEXT PRIMARY KEY, name TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS faces(roll_no TEXT, embedding BLOB)")
    return con

def save_student(roll_no, name, embeddings):
    con = connect()
    with con:
        con.execute("INSERT OR REPLACE INTO students VALUES(?,?)", (roll_no, name))
        con.execute("DELETE FROM faces WHERE roll_no=?", (roll_no,))
        con.executemany("INSERT INTO faces VALUES(?,?)",
                        [(roll_no, e.astype(np.float32).tobytes()) for e in embeddings])
    con.close()

def load_students():
    con = connect()
    students = dict(con.execute("SELECT roll_no, name FROM students"))
    faces = [(r, np.frombuffer(b, np.float32))
             for r, b in con.execute("SELECT roll_no, embedding FROM faces")]
    con.close()
    return students, faces
