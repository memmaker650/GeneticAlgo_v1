#!/bin/bash
# Builds the macOS app and packs it into a DMG.
#
#   ./build_dmg.sh          uses the tag of the current commit, or "dev"
#   ./build_dmg.sh v1.0.0   uses the given version
#
# Result: dist/AlgoritmosGeneticos-<version>.dmg
# Another Python can be chosen with: PYTHON=/path/to/python3 ./build_dmg.sh
set -euo pipefail
cd "$(dirname "$0")"

APP_NAME="Algoritmos Genéticos"
FILE_NAME="AlgoritmosGeneticos"
BUNDLE_ID="com.github.memmaker650.geneticalgo"
PYTHON="${PYTHON:-python3.14}"

if [[ "$(uname)" != "Darwin" ]]; then
    echo "Error: a DMG can only be built on macOS." >&2
    exit 1
fi
if ! "$PYTHON" -c 'import tkinter' 2>/dev/null; then
    echo "Error: $PYTHON is missing or does not include Tkinter." >&2
    exit 1
fi

VERSION="${1:-$(git describe --tags --exact-match 2>/dev/null || echo dev)}"
SAFE_VERSION="${VERSION//\//-}"  # A tag may contain "/"
# macOS only accepts numbers here: v1.2.3 -> 1.2.3
NUMBER="$(echo "$VERSION" | grep -oE '[0-9]+(\.[0-9]+){0,2}' | head -1 || true)"
NUMBER="${NUMBER:-0.0.0}"
DMG="dist/$FILE_NAME-$SAFE_VERSION.dmg"

echo "==> Preparing the build environment"
[[ -x build/venv/bin/python ]] || "$PYTHON" -m venv build/venv
build/venv/bin/python -m pip install --quiet --disable-pip-version-check \
    -r requirements.txt pyinstaller

echo "==> Building the app ($VERSION)"
build/venv/bin/python -m PyInstaller gui.py \
    --name "$FILE_NAME" --windowed --noconfirm --clean --log-level WARN \
    --osx-bundle-identifier "$BUNDLE_ID" \
    --specpath build --workpath build/work --distpath build/app
APP="build/app/$FILE_NAME.app"

PLIST="$APP/Contents/Info.plist"
plutil -replace CFBundleDisplayName -string "$APP_NAME" "$PLIST"
plutil -replace CFBundleShortVersionString -string "$NUMBER" "$PLIST"
plutil -replace CFBundleVersion -string "$NUMBER" "$PLIST"
# numpy needs macOS 14 or later
plutil -replace LSMinimumSystemVersion -string "14.0" "$PLIST"
# Changing the app breaks its signature, so sign it again. "-" is a local
# signature, without an Apple developer account
codesign --force --deep --sign - "$APP"
codesign --verify --deep --strict "$APP"

echo "==> Creating the DMG"
CONTENT="$(mktemp -d)"
trap 'rm -rf "$CONTENT"' EXIT
ditto "$APP" "$CONTENT/$APP_NAME.app"
ln -s /Applications "$CONTENT/Applications"
mkdir -p dist
hdiutil create -quiet -ov -volname "$APP_NAME" -srcfolder "$CONTENT" \
    -format UDZO "$DMG"
hdiutil verify -quiet "$DMG"

echo "==> Done: $DMG ($(du -h "$DMG" | cut -f1 | tr -d ' '))"
