import cv2
from domain.service import CameraService

class OpenCVCameraService(CameraService):
    def __init__(self, cam_index=0):
        self.cap = cv2.VideoCapture(cam_index)
        if not self.cap.isOpened():
            raise ValueError("Camera could not be opened.")
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

        # biar window bisa di-resize
        cv2.namedWindow("Camera", cv2.WINDOW_NORMAL)  

    def detect_presence(self) -> tuple[bool, float]:
        ret, frame = self.cap.read()
        if not ret:
            return False, 0.0
        
        # perkecil ukuran frame
        scale = 0.5
        small_frame = cv2.resize(frame, None, fx=scale, fy=scale)
        gray = cv2.cvtColor(small_frame, cv2.COLOR_BGR2GRAY)

        # deteksi wajah di frame kecil
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
        )

        # sesuaikan koordinat ke ukuran asli
        faces = [(int(x/scale), int(y/scale), int(w/scale), int(h/scale)) 
                 for (x, y, w, h) in faces]

        # gambar kotak wajah
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # tampilkan frame
        cv2.imshow("Camera", frame)

        # tombol keluar
        if cv2.waitKey(1) & 0xFF == ord("q"):
            self.release()
            return False, 0.0

        return (True, 0.9) if len(faces) > 0 else (False, 0.0)

    def release(self):
        self.cap.release()
        cv2.destroyAllWindows()
