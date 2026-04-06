from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import pyautogui
import asyncio
from winsdk.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as MediaManager


# noinspection PyProtectedMember
class VolumeController:
    VOLUME_STEP = 0.025

    def __init__(self):
        devices = AudioUtilities.GetSpeakers()
        interface = devices._dev.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        self._volume = cast(interface, POINTER(IAudioEndpointVolume))
        self._vol_min, self._vol_max, _ = self._volume.GetVolumeRange()

    def change(self, direction: str):
        current = self._volume.GetMasterVolumeLevel()
        step = (self._vol_max - self._vol_min) * self.VOLUME_STEP
        new_vol = current + step if direction == "up" else current - step
        new_vol = max(self._vol_min, min(self._vol_max, new_vol))
        self._volume.SetMasterVolumeLevel(new_vol, None)

    def up(self):
        self.change("up")

    def down(self):
        self.change("down")


async def _get_playing_status() -> bool:
    sessions = await MediaManager.request_async()
    current = sessions.get_current_session()
    if not current:
        return False
    await current.try_get_media_properties_async()
    status = current.get_playback_info().playback_status
    return status == 4  # status 4 = playing


# noinspection PyMethodMayBeStatic
class PlaybackController:
    def __init__(self):
        self._is_playing = asyncio.run(_get_playing_status())

    def pause(self):
        if self._is_playing:
            pyautogui.press("playpause")
            self._is_playing = False

    def play(self):
        if not self._is_playing:
            pyautogui.press("playpause")
            self._is_playing = True

    def seek_forward(self):
        pyautogui.press("right")

    def seek_backward(self):
        pyautogui.press("left")