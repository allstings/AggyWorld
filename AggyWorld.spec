# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for AggyWorld — builds a single standalone Windows exe.
#
# Build with (from the project root):
#     pyinstaller AggyWorld.spec
# Output: dist/AggyWorld.exe  (one-file bundle; highscore.md is written
# next to the exe on first score, not inside the temporary bundle).
#
# Set console=True below if you ever need to see crash/error output while
# troubleshooting a packaged build.

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Bundle all game assets (sprites, sounds; backgrounds/fonts are empty
        # placeholders today). The game resolves them from sys._MEIPASS when
        # frozen — see RESOURCE_DIR in game/config.py.
        ('assets', 'assets'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',      # not used; keeps the bundle smaller
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AggyWorld',
    debug=False,
    strip=False,
    upx=False,
    rename=False,
    runtime_tmpdir=None,
    console=False,              # windowed game — no terminal window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)