from controllers import VolumeController, PlaybackController


class GestureVolumeHandler:
    CONTROLLED_GESTURES = {"Thumb_Up": "up", "Thumb_Down": "down"}

    def __init__(self, volume_controller: VolumeController, interval: float = 0.2):
        self._volume = volume_controller
        self._interval = interval
        self._last_volume_time = 0.0

    def handle(self, label: str, current_time: float):
        if label not in self.CONTROLLED_GESTURES:
            return
        if current_time - self._last_volume_time < self._interval:
            return
        self._last_volume_time = current_time
        self._volume.change(self.CONTROLLED_GESTURES[label])


class GesturePlaybackHandler:
    CONTROLLED_GESTURES = {"Open_Palm": "pause", "Closed_Fist": "play", "Victory": "seek_forward", "Pointing_Up": "seek_backward"}
    REPEATABLE_GESTURES = {"Victory", "Pointing_Up"}

    def __init__(self, playback_controller: PlaybackController, interval: float = 1.0):
        self._playback = playback_controller
        self._interval = interval
        self._last_time = {}
        self._last_gesture = None

    def handle(self, label: str, current_time: float):
        if label not in self.CONTROLLED_GESTURES:
            return
        if label == self._last_gesture and label not in self.REPEATABLE_GESTURES:
            return
        if current_time - self._last_time.get(label, 0.0) < self._interval:
            return
        self._last_time[label] = current_time
        self._last_gesture = label
        getattr(self._playback, self.CONTROLLED_GESTURES[label])()