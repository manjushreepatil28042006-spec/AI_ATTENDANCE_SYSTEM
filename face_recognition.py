import numpy as np

THRESHOLD = 0.60  # cosine distance: lower is stricter. Tune on your own videos.

def distance(a, b):
    return 1 - float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

def match(embedding, faces):
    """Return (roll_no, distance); roll_no is None if nobody is close enough."""
    if not faces:
        return None, 1.0
    roll, d = min(((r, distance(embedding, e)) for r, e in faces), key=lambda x: x[1])
    return (roll if d <= THRESHOLD else None), d
