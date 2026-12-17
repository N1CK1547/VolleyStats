"""Build the standalone Windows application using the current Python environment."""
from pathlib import Path
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parent
subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile",
                "--windowed", "--name", "VolleyStats_Capture", "--collect-all", "customtkinter",
                "--collect-all", "imageio_ffmpeg",
                "--add-data", "video_assets;video_assets",
                "volley_scout_improved.py"], cwd=root, check=True)
shutil.copy2(root / "dist" / "VolleyStats_Capture.exe", root / "VolleyStats_Capture.exe")
