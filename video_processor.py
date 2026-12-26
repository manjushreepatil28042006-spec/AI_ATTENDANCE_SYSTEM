import cv2

def extract_frames(path, every_seconds=2):
    video = cv2.VideoCapture(path)
    step = max(1, int((video.get(cv2.CAP_PROP_FPS) or 25) * every_seconds))
    i = 0
    while video.grab():
        if i % step == 0:
            ok, frame = video.retrieve()
            if ok:
                yield frame
        i += 1
    video.release()
    