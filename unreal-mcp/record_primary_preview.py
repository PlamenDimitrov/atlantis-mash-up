"""Record the primary Windows display for a short editor preview."""
import ctypes
import subprocess
from pathlib import Path

ctypes.windll.user32.SetProcessDPIAware()
width = ctypes.windll.user32.GetSystemMetrics(0)
height = ctypes.windll.user32.GetSystemMetrics(1)
out = Path(__file__).parent / "previews" / "warrior_g0_main.mp4"
out.parent.mkdir(exist_ok=True)
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "gdigrab",
                "-framerate", "12", "-offset_x", "0", "-offset_y", "0",
                "-video_size", f"{width}x{height}", "-i", "desktop", "-t", "12",
                "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264",
                "-preset", "ultrafast", "-crf", "24", "-pix_fmt", "yuv420p",
                str(out)], check=True)
