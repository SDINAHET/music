"""Build the native desktop application on each operating system.

Requires: python -m pip install -r desktop/requirements.txt pyinstaller
External ffmpeg and deno binaries are bundled when found on PATH.
"""
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
extra = []
for binary in ("ffmpeg", "ffprobe", "deno"):
    path = shutil.which(binary)
    if path:
        extra += ["--add-binary", f"{path}{os.pathsep}bin"]
    else:
        print(f"WARNING: {binary} not found on PATH; runtime will require an external installation")
command = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm", "--clean", "--windowed", "--onedir",
    "--name", "MusicManager",
    "--distpath", str(OUT),
    "--workpath", str(ROOT / "build"),
    "--specpath", str(ROOT / "build"),
    "--collect-submodules", "yt_dlp",
    *extra,
    str(ROOT / "desktop" / "main.py"),
]
print("Building application for", sys.platform, flush=True)
subprocess.run(command, cwd=ROOT, check=True)
print("Created:", OUT / "MusicManager")
