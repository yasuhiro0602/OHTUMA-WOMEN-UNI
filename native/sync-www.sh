#!/usr/bin/env bash
# Refresh native/www/ from the master web build (repo root = otsuma-no-mikata/).
# MIKATA flight checklist A3: copy EVERY file index.html loads.
# Exclusions (Capacitor does not use them): sw.js, manifest.webmanifest.
# Abort if any source file is missing — never build with a silent gap.
# SRC is the parent of this native/ dir INSIDE the repo (no repo-external refs).
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"   # repo root (web files live here)
NATIVE_DIR="$(cd "$(dirname "$0")" && pwd)"
WWW_DIR="$NATIVE_DIR/www"
SRC="$APP_DIR"

FILES=(
  index.html
  terms.html
  privacy.html
  firebase-config.js
  version.json
  campus-map.jpg
  campus-map-tama.jpg
  splash-v4.jpg
  favicon.ico
  courses-light.js
  courses-rich-1.js
  courses-rich-2.js
  courses-rich-3.js
  courses-rich-4.js
  courses-rich-5.js
  courses-rich-6.js
  courses-rich-7.js
  courses-rich-8.js
  plan-meta.js
  deferred-i18n.js
  deferred-regplan.js
)

missing=0
for f in "${FILES[@]}"; do
  if [ ! -f "$SRC/$f" ]; then echo "MISSING: $SRC/$f" >&2; missing=1; fi
done
if [ ! -d "$SRC/icons" ]; then echo "MISSING: $SRC/icons/" >&2; missing=1; fi
if [ "$missing" -ne 0 ]; then
  echo "sync-www: source assets incomplete; aborting" >&2
  exit 1
fi

rm -rf "$WWW_DIR"
mkdir -p "$WWW_DIR/icons"
for f in "${FILES[@]}"; do cp "$SRC/$f" "$WWW_DIR/$f"; done
cp "$SRC/icons/icon-180.png"  "$WWW_DIR/icons/icon-180.png"
cp "$SRC/icons/icon-192.png"  "$WWW_DIR/icons/icon-192.png"
cp "$SRC/icons/icon-512.png"  "$WWW_DIR/icons/icon-512.png"
cp "$SRC/icons/icon-1024.png" "$WWW_DIR/icons/icon-1024.png"

echo "www/ refreshed from $SRC:"
ls -la "$WWW_DIR" "$WWW_DIR/icons"
md5sum "$WWW_DIR/index.html"
