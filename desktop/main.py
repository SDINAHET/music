"""Music Manager: standalone PySide6 desktop app for Windows, Linux and macOS."""
import os
import sys
import subprocess
from pathlib import Path
from urllib.parse import urlparse
from PySide6.QtCore import Qt, QSettings, QStandardPaths, QUrl
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QFileDialog, QFormLayout, QFrame,
    QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow, QMessageBox,
    QProgressBar, QPushButton, QStackedWidget, QVBoxLayout, QWidget
)
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from engine import DownloadWorker


def app_icon():
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    candidates = [
        base / "assets" / "music-manager.png",
        Path(__file__).resolve().parent / "assets" / "music-manager.png",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return QIcon(str(candidate))
    return QIcon()


def default_library():
    music = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.MusicLocation)
    return str(Path(music or str(Path.home() / "Music")) / "MusicManager")


def valid_url(value):
    try:
        p = urlparse(value.strip())
        return (p.scheme == "https" and p.hostname in
                ("youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be")
                and not p.username and not p.password)
    except ValueError:
        return False


STYLE = """
QMainWindow,QWidget { background: #191b1e; color: #e8ebee; font-family: 'Segoe UI', sans-serif; font-size: 13px; }
QFrame#nav { background: #24262a; border-right: 1px solid #34383d; }
QPushButton { background: #32363b; border: 1px solid #42474d; border-radius: 7px; padding: 10px 12px; text-align: left; }
QPushButton:hover { background: #41474e; }
QPushButton#primary { background: #53b8db; border: none; color: #071c23; font-weight: bold; text-align: center; }
QPushButton#primary:hover { background: #80d5ed; }
QPushButton:disabled { color: #8d9297; background: #303338; }
QLineEdit,QComboBox,QListWidget { background: #292c30; border: 1px solid #454a50; border-radius: 7px; padding: 8px; }
QProgressBar { background: #2b2e33; border: none; border-radius: 6px; height: 16px; text-align: center; }
QProgressBar::chunk { background: #53b8db; border-radius: 6px; }
QLabel#heading { font-size: 24px; font-weight: bold; }
QLabel#muted { color: #b1b8c0; }
QCheckBox { spacing: 8px; }
"""


class MusicManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("MusicManager", "MusicManager")
        self.target = self.settings.value("target", default_library())
        self.worker = None
        self.setWindowTitle("Music Manager")
        self.setWindowIcon(app_icon())
        self.resize(1000, 670)
        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.audio.setVolume(0.7)
        self.construct()
        self.reload_library()

    def construct(self):
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        nav = QFrame(objectName="nav")
        nav.setFixedWidth(235)
        side = QVBoxLayout(nav)
        title = QLabel("♫  MUSIC MANAGER")
        title.setStyleSheet("font-weight: bold; font-size: 17px; padding: 20px 6px;")
        side.addWidget(title)
        self.pages = QStackedWidget()
        self.make_home()
        self.make_downloader()
        self.make_library()
        self.make_settings()
        for i, caption in enumerate(("⌂  Accueil", "↓  Téléchargements", "♫  Bibliothèque", "⚙  Paramètres")):
            button = QPushButton(caption)
            button.clicked.connect(lambda _checked=False, n=i: self.show_page(n))
            side.addWidget(button)
        side.addStretch()
        side.addWidget(QLabel("V2.0 • Windows / Linux / macOS"))
        layout.addWidget(nav)
        layout.addWidget(self.pages, 1)
        self.setCentralWidget(container)
        self.setStyleSheet(STYLE)
        self.show_page(0)

    def page(self, heading):
        page = QWidget()
        body = QVBoxLayout(page)
        body.setContentsMargins(28, 26, 28, 26)
        body.setSpacing(14)
        header = QLabel(heading)
        header.setObjectName("heading")
        body.addWidget(header)
        self.pages.addWidget(page)
        return body

    def show_page(self, number):
        self.pages.setCurrentIndex(number)
        if number == 2:
            self.reload_library()

    def make_home(self):
        body = self.page("Accueil")
        body.addWidget(QLabel("Téléchargez et organisez vos fichiers audio et vidéo depuis une seule application."))
        go = QPushButton("↓  Nouveau téléchargement")
        go.setObjectName("primary")
        go.clicked.connect(lambda: self.show_page(1))
        body.addWidget(go)
        library = QPushButton("♫  Ouvrir la bibliothèque")
        library.clicked.connect(lambda: self.show_page(2))
        body.addWidget(library)
        body.addStretch()

    def make_downloader(self):
        body = self.page("Téléchargements")
        form = QFormLayout()
        self.url = QLineEdit()
        self.url.setPlaceholderText("https://www.youtube.com/watch?v=...")
        form.addRow("Lien YouTube :", self.url)
        self.format = QComboBox()
        self.format.addItems(["mp3", "m4a", "flac", "wav", "mp4"])
        form.addRow("Format :", self.format)
        self.quality = QComboBox()
        self.quality.addItems(["0", "320K", "256K", "192K", "128K"])
        form.addRow("Qualité (0 = meilleure VBR) :", self.quality)
        body.addLayout(form)
        self.cover = QCheckBox("Intégrer la pochette si disponible")
        self.cover.setChecked(True)
        self.playlist = QCheckBox("Télécharger la playlist (50 vidéos maximum)")
        self.consent = QCheckBox("Je dispose des droits ou d'une autorisation pour télécharger ce contenu.")
        for control in (self.cover, self.playlist, self.consent):
            body.addWidget(control)
        self.start_button = QPushButton("Télécharger et convertir")
        self.start_button.setObjectName("primary")
        self.start_button.clicked.connect(self.start_download)
        body.addWidget(self.start_button)
        self.stop_button = QPushButton("Annuler")
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.cancel_download)
        body.addWidget(self.stop_button)
        self.progress = QProgressBar()
        body.addWidget(self.progress)
        self.status = QLabel("Prêt")
        self.status.setObjectName("muted")
        self.status.setWordWrap(True)
        body.addWidget(self.status)
        body.addStretch()

    def start_download(self):
        if not valid_url(self.url.text()):
            QMessageBox.warning(self, "Lien invalide", "Saisissez un lien HTTPS YouTube valide.")
            return
        if not self.consent.isChecked():
            QMessageBox.warning(self, "Autorisation", "Confirmez les droits ou l'autorisation de téléchargement.")
            return
        if self.worker and self.worker.isRunning():
            return
        self.worker = DownloadWorker(self.url.text().strip(), self.target,
                                     self.format.currentText(), self.quality.currentText(),
                                     self.cover.isChecked(), self.playlist.isChecked())
        self.worker.progress.connect(self.on_progress)
        self.worker.finished_ok.connect(self.on_success)
        self.worker.failed.connect(self.on_failure)
        self.worker.finished.connect(self.on_finish)
        self.progress.setValue(0)
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.status.setText("Téléchargement en cours…")
        self.worker.start()

    def on_progress(self, percent, name):
        self.progress.setValue(int(percent))
        self.status.setText(name)

    def on_success(self, folder):
        self.status.setText("Terminé. Fichier enregistré dans " + folder)
        self.reload_library()

    def on_failure(self, error):
        self.status.setText("Erreur : " + error)
        QMessageBox.warning(self, "Téléchargement", error)

    def on_finish(self):
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

    def cancel_download(self):
        if self.worker:
            self.worker.cancel()
            self.status.setText("Annulation demandée…")

    def make_library(self):
        body = self.page("Bibliothèque")
        self.library_count = QLabel()
        body.addWidget(self.library_count)
        self.library = QListWidget()
        body.addWidget(self.library, 1)
        self.library.itemDoubleClicked.connect(self.play_selected)
        controls = QHBoxLayout()
        for text, callback in (
            ("▶  Lire", self.play_selected),
            ("■  Arrêter", self.player.stop),
            ("↻  Actualiser", self.reload_library),
            ("Ouvrir le dossier", self.open_folder)
        ):
            btn = QPushButton(text)
            btn.clicked.connect(callback)
            controls.addWidget(btn)
        body.addLayout(controls)

    def reload_library(self):
        if not hasattr(self, "library"):
            return
        self.library.clear()
        folder = Path(self.target)
        entries = sorted((p for p in folder.iterdir()
                          if p.is_file() and p.suffix.lower() in
                          (".mp3", ".m4a", ".wav", ".flac", ".mp4")),
                         key=lambda p: p.stat().st_mtime, reverse=True) if folder.is_dir() else []
        for p in entries:
            self.library.addItem(p.name)
            self.library.item(self.library.count() - 1).setData(Qt.ItemDataRole.UserRole, str(p))
        self.library_count.setText(f"{len(entries)} fichier(s) • {folder}")

    def play_selected(self, *_):
        item = self.library.currentItem()
        if item:
            self.player.setSource(QUrl.fromLocalFile(item.data(Qt.ItemDataRole.UserRole)))
            self.player.play()

    def open_folder(self):
        Path(self.target).mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(self.target))

    def make_settings(self):
        body = self.page("Paramètres")
        body.addWidget(QLabel("Dossier d'enregistrement des fichiers"))
        self.folder_label = QLabel(self.target)
        self.folder_label.setWordWrap(True)
        body.addWidget(self.folder_label)
        chooser = QPushButton("Choisir un dossier…")
        chooser.clicked.connect(self.select_folder)
        body.addWidget(chooser)
        body.addWidget(QLabel("Les paramètres sont mémorisés localement sur cet ordinateur."))
        body.addStretch()

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choisir le dossier", self.target)
        if folder:
            self.target = folder
            self.settings.setValue("target", folder)
            self.folder_label.setText(folder)
            self.reload_library()

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            QMessageBox.information(self, "Téléchargement en cours", "Annulez ou terminez le téléchargement avant de fermer.")
            event.ignore()
        else:
            super().closeEvent(event)


if __name__ == "__main__":
    if "--check-tools" in sys.argv:
        from engine import bundled_binary
        for tool in ("ffmpeg", "ffprobe", "deno"):
            binary = bundled_binary(tool)
            if not binary:
                print(f"ERROR: {tool} missing", flush=True)
                sys.exit(1)
            result = subprocess.run([binary, "-version" if tool != "deno" else "--version"],
                                    capture_output=True, text=True, timeout=20)
            if result.returncode:
                print(f"ERROR: {tool}: {result.stderr}", flush=True)
                sys.exit(result.returncode)
            print(f"OK: {tool} at {binary}", flush=True)
        sys.exit(0)
    app = QApplication(sys.argv)
    app.setApplicationName("Music Manager")
    app.setWindowIcon(app_icon())
    win = MusicManager()
    win.show()
    sys.exit(app.exec())
