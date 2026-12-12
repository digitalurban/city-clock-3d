#!/bin/sh
# Copies the web app (index.html, three.js and the sounds) into the Xcode project's Web folder.
# Xcode runs this automatically before every build; run it by hand after editing index.html if you like.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WEB="$ROOT/apple/CityClock/Web"
mkdir -p "$WEB"
rm -rf "$WEB/vendor" "$WEB/sfx"
cp "$ROOT/index.html" "$WEB/index.html"
cp -R "$ROOT/vendor" "$WEB/vendor"
cp -R "$ROOT/sfx" "$WEB/sfx"
echo "Synced web app into $WEB"
