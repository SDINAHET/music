"""Audio download worker. No subprocess shell and no server are required."""
from pathlib import Path
import os
import shutil
import sys
import yt_dlp
from PySide6.QtCore import QThread, Signal


def bundled_binary(name: str):
    filename = name + (".exe" if os.name == "nt" else "")
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    for folder in (base / "bin", Path(sys.executable).resolve().parent / "bin"):
        binary = folder / filename
        if binary.is_file():
            return str(binary)
    return shutil.which(name)


class DownloadWorker(QThread):
    progress = Signal(float, str)
    finished_ok = Signal(str)
    failed = Signal(str)

    def __init__(self, url, target, fmt, quality, cover, playlist):
        super().__init__()
        self.url = url
        self.target = Path(target)
        self.fmt = fmt
        self.quality = quality
        self.cover = cover
        self.playlist = playlist
        self._stop = False

    def cancel(self):
        self._stop = True

    def hook(self, item):
        if self._stop:
            raise RuntimeError("Téléchargement annulé")
        if item.get("status") == "downloading":
            total = item.get("total_bytes") or item.get("total_bytes_estimate") or 0
            done = item.get("downloaded_bytes") or 0
            percent = 100.0 * done / total if total else 0
            self.progress.emit(percent, Path(item.get("filename") or "").name)
        elif item.get("status") == "finished":
            self.progress.emit(100, "Conversion et métadonnées…")

    def run(self):
        try:
            self.target.mkdir(parents=True, exist_ok=True)
            ffmpeg = bundled_binary("ffmpeg")
            if not ffmpeg:
                raise RuntimeError("FFmpeg est introuvable. Installez FFmpeg ou utilisez une distribution avec FFmpeg intégré.")
            deno = bundled_binary("deno")
            if deno:
                os.environ["PATH"] = str(Path(deno).parent) + os.pathsep + os.environ.get("PATH", "")
            options = {
                "outtmpl": str(self.target / "%(title).150B [%(id)s].%(ext)s"),
                "noplaylist": not self.playlist,
                "playlistend": 50 if self.playlist else 1,
                "progress_hooks": [self.hook],
                "ffmpeg_location": str(Path(ffmpeg).parent),
                "ignoreerrors": False,
                "noprogress": True,
                "quiet": True,
                "no_warnings": False,
            }
            if self.fmt == "mp4":
                options.update({"format": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]", "merge_output_format": "mp4"})
            else:
                options.update({"format": "bestaudio/best", "postprocessors": [{
                    "key": "FFmpegExtractAudio", "preferredcodec": self.fmt,
                    "preferredquality": self.quality,
                }]})
            if self.cover and self.fmt in ("mp3", "m4a", "mp4"):
                options.setdefault("postprocessors", []).append({"key": "EmbedThumbnail"})
                options["writethumbnail"] = True
            options.setdefault("postprocessors", []).append({"key": "FFmpegMetadata"})
            with yt_dlp.YoutubeDL(options) as ydl:
                result = ydl.download([self.url])
            if result != 0:
                raise RuntimeError(f"yt-dlp a renvoyé le code {result}")
            self.finished_ok.emit(str(self.target))
        except Exception as exc:
            self.failed.emit(str(exc))
