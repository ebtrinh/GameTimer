# -*- mode: python ; coding: utf-8 -*-
import shutil
import os

a = Analysis(
    ['game_timer.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='GameTimer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# Copy config.json to dist so the exe always has the latest version
dist_dir = os.path.join(SPECPATH, 'dist')
os.makedirs(dist_dir, exist_ok=True)
src_config = os.path.join(SPECPATH, 'config.json')
if os.path.exists(src_config):
    shutil.copy2(src_config, os.path.join(dist_dir, 'config.json'))
