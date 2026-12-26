import os
from datetime import datetime
import numpy as np
import pandas as pd
from database import load_students
from face_detection import get_faces
from face_recognition import match, distance
from video_processor import extract_frames

MIN_FRAMES = 2  # seen at least this often to count

def take_attendance(video_path):
    students, faces = load_students()
    seen = {}
    unknown = []  # [embedding, crop, count]
    for frame in extract_frames(video_path):
        this_frame = set()
        for f in get_faces(frame):
            emb = np.array(f["embedding"])
            roll, _ = match(emb, faces)
            if roll:
                this_frame.add(roll)
                continue
            for u in unknown:  # group repeats of the same unknown person
                if distance(emb, u[0]) <= 0.60:
                    u[2] += 1
                    break
            else:
                a = f["facial_area"]
                x, y = max(a["x"], 0), max(a["y"], 0)
                unknown.append([emb, frame[y:y + a["h"], x:x + a["w"]].copy(), 1])
        for roll in this_frame:
            seen[roll] = seen.get(roll, 0) + 1

    rows = [{"Roll No": r, "Name": n,
             "Status": "Present" if seen.get(r, 0) >= MIN_FRAMES else "Absent",
             "Frames seen": seen.get(r, 0)} for r, n in sorted(students.items())]
    crops = []
    for u in unknown:
        if u[2] >= MIN_FRAMES:
            crops.append(u[1])
            rows.append({"Roll No": "-", "Name": f"Unknown {len(crops)}",
                         "Status": "Unrecognized", "Frames seen": u[2]})
    return pd.DataFrame(rows), crops

def save_report(df):
    os.makedirs("attendance_reports", exist_ok=True)
    path = f"attendance_reports/attendance_{datetime.now():%Y%m%d_%H%M%S}.csv"
    df.to_csv(path, index=False)
    return path
