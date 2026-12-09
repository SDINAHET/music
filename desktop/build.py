"""Build the native desktop app and bundle real FFmpeg, FFprobe and Deno executables.

On Windows, Chocolatey may expose tiny shim launchers. Never ship these shims:
the actual static executables must be copied into vendor/bin first.
"""
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
VENDOR = ROOT / "vendor" / "bin"
extra = []
icons = ROOT / "desktop" / "assets"
if not (icons / "music-manager.png").is_file():
    raise SystemExit("ERROR: icons missing; run python desktop/generate_icons.py before building.")
icon = icons / ("music-manager.ico" if os.name == "nt" else "music-manager.icns" if sys.platform == "darwin" else "music-manager.png")
if not icon.is_file():
    raise SystemExit(f"ERROR: application icon missing: {icon}")

for binary in ("ffmpeg", "ffprobe", "deno"):
    suffix = ".exe" if os.name == "nt" else ""
    vendor_file = VENDOR / (binary + suffix)
    found = vendor_file if vendor_file.is_file() else shutil.which(binary)
    if not found:
        raise SystemExit(f"ERROR: {binary} is required to build the installer.")
    source = Path(found).resolve()
    # On Windows, Chocolatey shims are launchers, not ffmpeg/deno executables.
    if os.name == "nt" and source.stat().st_size < 1_000_000:
        raise SystemExit(f"ERROR: {binary} at {source} appears to be a shim; bundle the real executable instead.")
    extra += ["--add-binary", f"{source}{os.pathsep}bin"]
    print(f"Bundling {binary}: {source} ({source.stat().st_size} bytes)", flush=True)

command = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm", "--clean", "--windowed", "--onedir",
    "--name", "MusicManager",
    "--distpath", str(OUT),
    "--workpath", str(ROOT / "build"),
    "--specpath", str(ROOT / "build"),
    "--collect-submodules", "yt_dlp",
    "--icon", str(icon),
    "--add-data", f"{icons / 'music-manager.png'}{os.pathsep}assets",
    *extra,
    str(ROOT / "desktop" / "main.py"),
]
subprocess.run(command, cwd=ROOT, check=True)

# Verify that the actual executables are present before packaging.
bundle_root = OUT / ("MusicManager.app/Contents/Frameworks" if sys.platform == "darwin" else "MusicManager")
for binary in ("ffmpeg", "ffprobe", "deno"):
    name = binary + (".exe" if os.name == "nt" else "")
    candidates = [
        bundle_root / "_internal" / "bin" / name,
        bundle_root / "bin" / name,
        OUT / "MusicManager.app" / "Contents" / "Frameworks" / "bin" / name,
        OUT / "MusicManager.app" / "Contents" / "Resources" / "bin" / name,
    ]
    match = next((p for p in candidates if p.is_file()), None)
    if match is None:
        raise SystemExit(f"ERROR: packaged {name} is missing: {candidates}")
    print(f"Verified bundled binary: {match}", flush=True)
print("Created:", OUT / "MusicManager")
