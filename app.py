import os
import cv2
import streamlit as st
import courses
import admin
from attendance import take_attendance, save_report
from database import load_students
from student_registration import register_all

st.set_page_config(page_title="AI Attendance", page_icon="🎓", layout="wide")
st.title("🎓 AI Attendance System")

def register_face(roll, name, photos):
    folder = os.path.join("dataset/students", f"{roll}_{name}")
    os.makedirs(folder, exist_ok=True)
    for i, p in enumerate(photos):
        ext = os.path.splitext(p.name)[1]
        with open(os.path.join(folder, f"{i}{ext}"), "wb") as f:
            f.write(p.getbuffer())
    register_all()
    return roll in load_students()[0]
if "user" not in st.session_state and st.sidebar.checkbox("Admin page"):
    admin.show()
    st.stop()
    

# ---------- Login and registration ----------
if "user" not in st.session_state:
    role = st.radio("I am a", ["Teacher", "Student"], horizontal=True)
    login_tab, signup_tab = st.tabs(["Log in", "Register"])
    id_label = "Teacher ID" if role == "Teacher" else "Roll number"

    with login_tab:
        uid = st.text_input(id_label, key="login_id").strip()
        pw = st.text_input("Password", type="password", key="login_pw")
        if st.button("Log in", type="primary"):
            if courses.check_login(uid, role, pw):
                st.session_state.user = (uid, role)
                st.rerun()
            st.error("Wrong ID or password")

    with signup_tab:
        new_id = st.text_input(id_label, key="new_id").strip()
        name = st.text_input("Full name").strip()
        new_pw = st.text_input("Choose a password", type="password", key="new_pw")
        photos = []
        if role == "Student":
            photos = st.file_uploader("Your photos (3 to 5, only your face)",
                                      type=["jpg", "jpeg", "png"],
                                      accept_multiple_files=True)
        if st.button("Register"):
            if not (new_id.isalnum() and name.replace(" ", "").isalnum() and new_pw):
                st.error("Use letters and numbers for ID and name, and set a password.")
            elif role == "Teacher":
                if courses.add_user(new_id, role, name, new_pw):
                    st.success("Registered. Now log in.")
                else:
                    st.error("That ID is already registered.")
            elif new_id in load_students()[0]:
                st.error("That roll number is already registered.")
            elif not photos:
                st.error("Add your photos.")
            else:
                with st.spinner("Learning your face..."):
                    ok = register_face(new_id, name, photos)
                if ok and courses.add_user(new_id, role, name, new_pw):
                    st.success("Registered. Now log in.")
                else:
                    st.error("Registration failed. Try clearer photos.")
    st.stop()

uid, role = st.session_state.user
if st.sidebar.button("Log out"):
    st.session_state.clear()
    st.rerun()

# ---------- Student page ----------
if role == "Student":
    st.subheader("Choose your subjects")
    subjects = courses.all_subjects()
    if not subjects:
        st.info("No subjects yet. Check again after a teacher creates one.")
    else:
        chosen = st.multiselect(
            "Subjects", list(subjects),
            default=[c for c in courses.student_subjects(uid) if c in subjects],
            format_func=subjects.get)
        if st.button("Save enrollment", type="primary"):
            courses.set_student_subjects(uid, chosen)
            st.success("Enrollment saved")
    st.stop()

# ---------- Teacher page ----------
mine = courses.teacher_subjects(uid)
students = load_students()[0]
take_tab, subject_tab = st.tabs(["📹 Take attendance", "📚 My subjects"])

with subject_tab:
    code = st.text_input("Subject code").strip()
    title = st.text_input("Subject name").strip()
    if st.button("Create subject"):
        if code and title and courses.add_subject(code, title, uid):
            st.rerun()
        st.error("Enter both fields. The code must be new.")
    for c, t in mine.items():
        with st.expander(f"{c} - {t}"):
            rows = [{"Roll No": r, "Name": students.get(r, "")} for r in courses.enrolled(c)]
            if rows:
                st.table(rows)
            else:
                st.write("No students enrolled yet.")

with take_tab:
    if not mine:
        st.info("Create a subject in the My subjects tab first.")
        st.stop()
    subject = st.selectbox("Subject", list(mine), format_func=lambda c: f"{c} - {mine[c]}")
    video = st.file_uploader("Upload classroom video", type=["mp4", "avi", "mov"])
    if video and st.button("Take attendance", type="primary"):
        rolls = courses.enrolled(subject)
        if not rolls:
            st.warning("No students have enrolled in this subject.")
        else:
            os.makedirs("uploaded_videos", exist_ok=True)
            path = os.path.join("uploaded_videos", os.path.basename(video.name))
            with open(path, "wb") as f:
                f.write(video.getbuffer())
            with st.spinner("Scanning faces..."):
                df, crops = take_attendance(path)
            df = df[df["Roll No"].isin(rolls + ["-"])].copy()
            df.insert(0, "Subject", subject)
            st.session_state.result = (subject, df, crops)

    result = st.session_state.get("result")
    if result and result[0] == subject:
        _, df, crops = result
        edited = st.data_editor(
            df, hide_index=True, key=f"editor_{subject}",
            disabled=["Subject", "Roll No", "Name", "Frames seen"],
            column_config={"Status": st.column_config.SelectboxColumn(
                options=["Present", "Absent", "Unrecognized"])})
        if crops:
            st.image([cv2.cvtColor(x, cv2.COLOR_BGR2RGB) for x in crops], width=120)
        if st.button("Save report"):
            st.success(f"Saved to {save_report(edited)}")
        st.download_button("Download CSV", edited.to_csv(index=False),
                           f"{subject}_attendance.csv", "text/csv")
        