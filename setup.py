import os
import customtkinter as ctk

os.environ["GLOG_minloglevel"] = "3"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
_devnull_fd = open(os.devnull, 'w')
_old_stderr = os.dup(2)
os.dup2(_devnull_fd.fileno(), 2)

MANUAL = """
ACTIVATION
  Hold Victory with RIGHT hand to enable
  Drop Victory to disable all controls

PLAYBACK (LEFT hand, while Victory held)
  Open Palm   ->  Pause
  Closed Fist ->  Play
  Victory     ->  Seek Forward
  Pointing Up ->  Seek Backward

VOLUME (LEFT hand, while Victory held)
  Thumb Up    ->  Volume Up
  Thumb Down  ->  Volume Down

NOTES
  Pause, Play, and Volume work across all platforms (YouTube, Netflix, Spotify, etc.)
  Seek Forward and Backward require the video player to be focused.
"""

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
THEME = {"bg": "#0d0f14", "panel": "#13161e", "accent": "#4f8ef7", "accent2": "#7c3aed", "success": "#22c55e",
         "danger": "#ef4444", "muted": "#4b5563", "text": "#e2e8f0", "text_dim": "#94a3b8", "border": "#1e2433",
         "accent_hover": "#3b72d9", "stop_hover": "#1e2433", "accent_disabled": "#2a4a7f",}