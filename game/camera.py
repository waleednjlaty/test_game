import cv2

try:
    import mediapipe as mp
except Exception:
    mp = None


class CameraTracker:
    """Optional webcam tracker: index fingertip pointer, pinch gesture and face detection."""

    def __init__(self, camera_index=0):
        self.capture = None
        self.hands = None
        self.face = None
        self.enabled = False
        self.show_preview = True
        self.frame = None
        self.pointer = None
        self.pinch = False
        self.face_detected = False
        self.error = None
        try:
            self.capture = cv2.VideoCapture(camera_index)
            if not self.capture.isOpened():
                raise RuntimeError("No webcam could be opened")
            self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.face = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
            if mp is not None:
                self.hands = mp.solutions.hands.Hands(
                    static_image_mode=False,
                    max_num_hands=1,
                    min_detection_confidence=0.55,
                    min_tracking_confidence=0.5,
                )
            self.enabled = True
        except Exception as exc:
            self.error = str(exc)
            self.close()

    def update(self):
        if not self.enabled or self.capture is None:
            return
        ok, frame = self.capture.read()
        if not ok:
            return
        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        self.face_detected = False
        if self.face is not None:
            faces = self.face.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(65, 65))
            self.face_detected = len(faces) > 0
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (80, 220, 100), 2)
        self.pointer = None
        self.pinch = False
        if self.hands is not None:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = self.hands.process(rgb)
            if result.multi_hand_landmarks:
                hand = result.multi_hand_landmarks[0].landmark
                index_tip, thumb_tip = hand[8], hand[4]
                self.pointer = (float(index_tip.x), float(index_tip.y))
                dx, dy = index_tip.x - thumb_tip.x, index_tip.y - thumb_tip.y
                self.pinch = (dx * dx + dy * dy) ** 0.5 < 0.055
                h, w = frame.shape[:2]
                cv2.circle(frame, (int(index_tip.x * w), int(index_tip.y * h)), 9, (40, 240, 90), -1)
        self.frame = frame

    def close(self):
        self.enabled = False
        if self.capture is not None:
            self.capture.release()
            self.capture = None
        if self.hands is not None:
            try:
                self.hands.close()
            except Exception:
                pass
            self.hands = None
