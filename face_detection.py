from deepface import DeepFace

def get_faces(image):
    """MTCNN detects and aligns faces; ArcFace turns each into a feature vector."""
    try:
        return DeepFace.represent(image, model_name="ArcFace",
                                  detector_backend="mtcnn", align=True)
    except ValueError:  # no face found
        return []