# Music Manager V2 — Application de bureau

Branche expérimentale : `feat/music-manager-desktop-v2`.

Ce prototype **ne remplace pas** le service Docker de la branche `main`.

## Fonctionnalités

- Interface native PySide6 (Windows, Ubuntu et macOS)
- Téléchargement de vidéos autorisées en MP3, M4A, FLAC, WAV ou MP4
- Progression et signalement des erreurs
- Bibliothèque locale, lecture audio et choix du répertoire d'enregistrement
- Aucun serveur local ni port réseau nécessaire pour la version bureau

## Exécuter depuis les sources

Installer Python 3.12, FFmpeg et Deno, puis :

```bash
git checkout feat/music-manager-desktop-v2
python -m venv .venv
# Linux/macOS :
source .venv/bin/activate
# Windows PowerShell : .\.venv\Scripts\Activate.ps1
python -m pip install -r desktop/requirements.txt
python desktop/main.py
```

Sous Ubuntu, prévoir les bibliothèques Qt multimédia et graphiques nécessaires au système.

## Construire une application

```bash
python -m pip install -r desktop/requirements.txt pyinstaller
python desktop/build.py
```

Le script inclut FFmpeg, FFprobe et Deno s'ils sont présents dans le PATH. Vérifier la disponibilité des binaires dans le paquet construit.

## Construire un installateur

Les tâches GitHub Actions de `.github/workflows/desktop-build.yml` tentent de créer :

- Windows : `MusicManager-Setup-windows-x64.exe` via Inno Setup
- Ubuntu x86-64 : `music-manager_2.0.0_amd64.deb`
- macOS : `MusicManager-macOS.dmg` (architecture du runner macOS)

Ouvrir **Actions > Build desktop installers**, sélectionner la branche puis consulter les *Artifacts* de l'exécution réussie.

**Important** : GitHub Actions ne signe pas automatiquement les installeurs. Les contrôles Windows SmartScreen / Gatekeeper peuvent afficher des avertissements. Le DMG macOS doit être signé et notarisé avant distribution publique.

## Stockage

Par défaut, Music Manager utilise le dossier Musique de l'utilisateur, sous-dossier `MusicManager`. Le dossier est configurable via Paramètres.

## Limites

- Prototype non certifié : tests de compilation, fonctionnement réel et validation visuelle nécessaires.
- Une tâche de téléchargement à la fois, playlists limitées à 50 vidéos.
- Pas de synchronisation entre appareils, pas de base SQLite et pas de mise à jour automatique pour l'instant.
- La commande d'annulation est prise en compte au prochain événement de progression, pas nécessairement immédiatement pendant le post-traitement.
- Certaines vidéos ne sont pas téléchargeables selon la disponibilité et les conditions du fournisseur.

Utiliser uniquement pour les contenus dont le téléchargement est autorisé.
