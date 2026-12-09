#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
VERSION=2.0.0
STAGING="$(mktemp -d)"
trap 'rm -rf "$STAGING"' EXIT
mkdir -p "$STAGING/DEBIAN" "$STAGING/opt/music-manager" "$STAGING/usr/share/applications" "$STAGING/usr/share/icons/hicolor/256x256/apps" "$STAGING/usr/bin"
cp -a dist/MusicManager/. "$STAGING/opt/music-manager/"
cp desktop/assets/music-manager.png "$STAGING/usr/share/icons/hicolor/256x256/apps/music-manager.png"
cat > "$STAGING/DEBIAN/control" <<EOF
Package: music-manager
Version: $VERSION
Section: sound
Priority: optional
Architecture: amd64
Maintainer: Music Manager contributors
Depends: libc6, libgl1, libegl1, libxkbcommon0
Description: Music Manager desktop audio library and downloads
EOF
cat > "$STAGING/usr/share/applications/music-manager.desktop" <<EOF
[Desktop Entry]
Name=Music Manager
Exec=/opt/music-manager/MusicManager
Terminal=false
Icon=music-manager
Type=Application
Categories=AudioVideo;Audio;
EOF
ln -s /opt/music-manager/MusicManager "$STAGING/usr/bin/music-manager"
mkdir -p dist
dpkg-deb --build --root-owner-group "$STAGING" "dist/music-manager_${VERSION}_amd64.deb"
