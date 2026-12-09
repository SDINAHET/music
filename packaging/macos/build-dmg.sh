#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
APP="dist/MusicManager.app"
test -d "$APP"
mkdir -p dist/dmg
cp -R "$APP" dist/dmg/
ln -s /Applications dist/dmg/Applications
hdiutil create -volname "Music Manager" -srcfolder dist/dmg -ov -format UDZO "dist/MusicManager-macOS.dmg"
