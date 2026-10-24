#!/bin/sh
# Builds dist/eo-pa.zip, dist/eo-da.zip, dist/eo-sms.zip from plugins/ (the Skool fallback channel).
# Each zip has the plugin folder's contents at its root (.claude-plugin/, commands/, skills/, ...).
set -e
cd "$(dirname "$0")/.."
mkdir -p dist
for p in eo-pa eo-da eo-sms; do
  rm -f "dist/$p.zip"
  (cd "plugins/$p" && zip -qr "../../dist/$p.zip" . -x '*.DS_Store' -x '*__pycache__*' -x '*.pyc')
  echo "dist/$p.zip $(du -h "dist/$p.zip" | cut -f1)"
done
