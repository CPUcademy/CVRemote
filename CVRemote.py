import threading
import time
import cv2
import mediapipe as mp
import numpy as np

from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from handlers import *
from user_interface import *


class CVRemoteApp(ctk.CTk):
    MODEL_PATH = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "gesture_recognizer.task")
    VOLUME_INTERVAL = 0.2
    PLAYBACK_INTERVAL = 1.0
    WIN_W, WIN_H = 1020, 620

    def __init__(self):
        super().__init__()
        self.__initializeWindow()
        self.__initializeVariables()
        self.__initializeControllers()
        self.__initializeUI()

    def __initializeWindow(self):
        self.title("CVRemote")
        self.configure(fg_color=THEME["bg"])
        self.resizable(False, False)
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{self.WIN_W}x{self.WIN_H}+{(sw - self.WIN_W) // 4}+{(sh - self.WIN_H) // 6}")

        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        ico_path = os.path.join(base_dir, "CVRemote_logo_ico.ico")
        if os.path.exists(ico_path):
            self.iconbitmap(ico_path)

    def __initializeVariables(self):
        self._running = False
        self._thread = None
        self._cap = None

    def __initializeControllers(self):
        self._volume_controller = VolumeController()
        self._playback_controller = PlaybackController()
        self._volume_handler = GestureVolumeHandler(self._volume_controller, interval=self.VOLUME_INTERVAL)
        self._playback_handler = GesturePlaybackHandler(self._playback_controller, interval=self.PLAYBACK_INTERVAL)

    def __initializeUI(self):
        self._ui = CVRemoteUI(self, on_start=self._start, on_stop=self._stop)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _camera_loop(self):
        try:
            options = vision.GestureRecognizerOptions(base_options=python.BaseOptions(model_asset_path=self.MODEL_PATH),
                num_hands=2, min_hand_detection_confidence=0.5, min_hand_presence_confidence=0.5, min_tracking_confidence=0.5, )
            recognizer = self.__createRecognizer(options)

            self._cap = cv2.VideoCapture(0)
            if not self._cap.isOpened():
                self.after(0, self._ui.set_status, "Error - cannot open camera", THEME["danger"])
                self._running = False
                return
            self.after(0, self._ui.set_status, "Active - camera running", THEME["success"])

            frame_count = 0
            with recognizer as rec:
                while self._running and self._cap.isOpened():
                    success, frame = self._cap.read()
                    if not success:
                        break
                    frame_count += 1
                    if frame_count % 2 != 0:
                        continue
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frame_rgb = np.ascontiguousarray(frame_rgb, dtype=np.uint8)
                    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
                    self._parse_gestures(rec.recognize(mp_image), time.time())
        except Exception as e:
            self.after(0, self._ui.set_status, f"Error - {e}", THEME["danger"])
        finally:
            self.__releaseCamera()

    @staticmethod
    def __createRecognizer(options):
        devnull, old_stderr = open(os.devnull, "w"), os.dup(2)
        try:
            os.dup2(devnull.fileno(), 2)
            return vision.GestureRecognizer.create_from_options(options)
        finally:
            os.dup2(old_stderr, 2)
            os.close(old_stderr)
            devnull.close()

    def __releaseCamera(self):
        if self._cap:
            self._cap.release()
            self._cap = None
        if self._running:
            self._running = False
            # noinspection PyTypeChecker
            self.after(0, lambda: self._ui.set_buttons(start_enabled=True))

    def _parse_gestures(self, results, current_time: float):
        if not results.gestures:
            return
        right_gesture = None
        for i, gesture in enumerate(results.gestures):
            if results.handedness[i][0].category_name == "Right":
                right_gesture = gesture[0].category_name
        if right_gesture != "Victory":
            return
        for i, gesture in enumerate(results.gestures):
            if results.handedness[i][0].category_name == "Left":
                label = gesture[0].category_name
                self._volume_handler.handle(label, current_time)
                self._playback_handler.handle(label, current_time)

    def _start(self):
        if self._running:
            return
        self._running = True
        self._ui.set_status("Starting - initialising camera...", THEME["accent"])
        self._ui.set_buttons(start_enabled=False)
        self._thread = threading.Thread(target=self._camera_loop, daemon=True)
        self._thread.start()

    def _stop(self):
        self._running = False
        self._ui.set_status("Stopping - releasing camera...", THEME["text_dim"])
        self._ui.set_buttons(start_enabled=False)
        self._poll_stop()

    def _poll_stop(self):
        if self._thread and self._thread.is_alive():
            # noinspection PyTypeChecker
            self.after(100, self._poll_stop)
        else:
            self._ui.set_buttons(start_enabled=True)
            self._ui.set_status("Idle - camera inactive", THEME["muted"])

    def _on_close(self):
        self._running = False
        self.destroy()


if __name__ == "__main__":
    CVRemoteApp().mainloop()