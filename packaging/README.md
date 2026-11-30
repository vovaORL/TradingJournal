# Linux AppImage

Build on x86_64 Linux using Python, system Tcl/Tk, `requirements-build.txt`, and `appimagetool`. Run `packaging/build-appimage.sh`; optionally set `PYTHON`, `APPIMAGETOOL`, and `APPIMAGE_RUNTIME` to their paths. Output and SHA256SUMS are written under `dist/`.

The AppImage uses the existing `~/.config/TradingJournal` directory for the SQLite database, language settings, and trade images. It does not bundle those files. An XDG desktop entry can point at the AppImage with `Terminal=false` and use the supplied icon. The Arch-built image requires compatible glibc and FUSE; test on the target system.
