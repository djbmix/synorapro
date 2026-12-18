#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PYTHONIOENCODING=utf-8 PIP_NO_COMPILE=1
echo "== COMPROBANDO EL MAC =="
echo "macOS $(sw_vers -productVersion) | CPU: $(uname -m)"
if [ "$(uname -m)" != "arm64" ]; then echo "ERROR: este Mac NO es Apple Silicon."; exit 1; fi
for t in sips iconutil hdiutil codesign file; do command -v $t >/dev/null || { echo "FALTA $t"; exit 1; }; done

PY=""
for c in /Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 \
         /Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13 \
         /Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11 \
         /opt/homebrew/bin/python3.12 /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3.11; do
  [ -x "$c" ] || continue
  OK=$("$c" -c "import sys,platform; print(1 if (3,9)<=sys.version_info[:2]<=(3,13) and platform.machine()=='arm64' else 0)" 2>/dev/null)
  if [ "$OK" = "1" ]; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo ""
  echo "NO hay un Python valido (3.11 a 3.13 de python.org)."
  echo "Instala Python 3.12 ('macOS 64-bit universal2 installer') y vuelve a ejecutar este script."
  open "https://www.python.org/downloads/macos/"
  exit 1
fi
echo "Python OK: $PY ($("$PY" --version))"

set -e
rm -rf .venv build dist dmg icon.iconset
"$PY" -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt certifi
QT_QPA_PLATFORM=offscreen python -c "import PySide6.QtWidgets, mutagen, certifi; print('Dependencias OK')"

mkdir icon.iconset
for s in 16 32 128 256 512; do
  sips -z $s $s assets/icon.png --out icon.iconset/icon_${s}x${s}.png >/dev/null
  sips -z $((s*2)) $((s*2)) assets/icon.png --out icon.iconset/icon_${s}x${s}@2x.png >/dev/null
done
iconutil -c icns icon.iconset -o assets/icon.icns

export MACOSX_DEPLOYMENT_TARGET=13.0
pyinstaller --windowed --noconfirm --name "Synora Pro" --icon assets/icon.icns \
  --add-data "assets/icon.png:assets" --osx-bundle-identifier com.bmix.synorapro main.py
codesign --force --deep --sign - "dist/Synora Pro.app"
echo ">> Arquitectura de la app: $(file "dist/Synora Pro.app/Contents/MacOS/Synora Pro" | sed 's/.*: //')"

open "dist/Synora Pro.app"
read -p "¿Abrió y funciona bien? Cierra la app (Cmd+Q) y pulsa ENTER para crear el DMG, o Ctrl+C para cancelar " _

mkdir dmg && cp -R "dist/Synora Pro.app" dmg/ && ln -s /Applications dmg/Applications
hdiutil create -volname "Synora Pro" -srcfolder dmg -ov -format UDZO Synora-Pro-apple-silicon.dmg
echo ">> LISTO: $(pwd)/Synora-Pro-apple-silicon.dmg"
open .
