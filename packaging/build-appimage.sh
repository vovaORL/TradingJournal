#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-$ROOT/.venv/bin/python}"
APPIMAGETOOL="${APPIMAGETOOL:-appimagetool}"
BUILD_DIR="${BUILD_DIR:-$ROOT/build/linux}"
DIST_DIR="${DIST_DIR:-$ROOT/dist}"
mkdir -p "$BUILD_DIR" "$DIST_DIR"
"$PYTHON" -m PyInstaller --noconfirm --clean --onedir --windowed --name TradingJournal \
  --distpath "$BUILD_DIR/dist" --workpath "$BUILD_DIR/work" --specpath "$BUILD_DIR" \
  --collect-all customtkinter --hidden-import PIL._tkinter_finder --hidden-import matplotlib.backends.backend_tkagg \
  --add-data "$ROOT/icon.png:." --add-data "$ROOT/Image_for_app:Image_for_app" \
  "$ROOT/main.py"
APPDIR="$BUILD_DIR/TradingJournal.AppDir"
rm -rf -- "$APPDIR"
mkdir -p "$APPDIR/usr/bin"
cp -a "$BUILD_DIR/dist/TradingJournal/." "$APPDIR/usr/bin/"
cp "$ROOT/packaging/TradingJournal.desktop" "$APPDIR/TradingJournal.desktop"
cp "$ROOT/icon.png" "$APPDIR/TradingJournal.png"
cat > "$APPDIR/AppRun" <<'RUN'
#!/usr/bin/env bash
HERE="$(cd -- "$(dirname -- "$(readlink -f -- "$0")")" && pwd)"
exec "$HERE/usr/bin/TradingJournal" "$@"
RUN
chmod +x "$APPDIR/AppRun"
RUNTIME_ARGS=()
if [[ -n "${APPIMAGE_RUNTIME:-}" ]]; then RUNTIME_ARGS=(--runtime-file "$APPIMAGE_RUNTIME"); fi
ARCH=x86_64 "$APPIMAGETOOL" "${RUNTIME_ARGS[@]}" "$APPDIR" "$DIST_DIR/TradingJournal-x86_64.AppImage"
(cd "$DIST_DIR" && sha256sum TradingJournal-x86_64.AppImage > SHA256SUMS)
