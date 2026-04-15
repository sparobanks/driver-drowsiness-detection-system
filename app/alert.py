import os
import platform
import subprocess
import time


_last_alert_time = 0.0


def play_alert_sound(sound_file: str = "assets/alarm.wav", cooldown_seconds: float = 2.5) -> None:
    global _last_alert_time

    now = time.time()
    if now - _last_alert_time < cooldown_seconds:
        return

    if not os.path.exists(sound_file):
        return

    system_name = platform.system()

    try:
        if system_name == "Darwin":
            subprocess.Popen(["afplay", sound_file])
        elif system_name == "Windows":
            import winsound
            winsound.PlaySound(sound_file, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            subprocess.Popen(["aplay", sound_file])

        _last_alert_time = now
    except Exception:
        pass