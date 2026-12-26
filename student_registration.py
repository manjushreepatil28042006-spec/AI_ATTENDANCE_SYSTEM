import os
import cv2
import numpy as np
from database import save_student
from face_detection import get_faces

FOLDER = "dataset/students"  # one folder per student: 101_Asha/photo1.jpg

def register_all():
    for folder in sorted(os.listdir(FOLDER)):
        path = os.path.join(FOLDER, folder)
        if not os.path.isdir(path) or "_" not in folder:
            continue
        roll, name = folder.split("_", 1)
        embeddings = []
        for file in os.listdir(path):
            image = cv2.imread(os.path.join(path, file))
            if image is None:
                continue
            found = get_faces(image)
            if len(found) != 1:
                print(f"Skipped {folder}/{file}: {len(found)} faces")
                continue
            embeddings.append(np.array(found[0]["embedding"]))
        if embeddings:
            save_student(roll, name, embeddings)
        print(f"{roll} {name}: {len(embeddings)} photos registered")

if __name__ == "__main__":
    register_all()
    
