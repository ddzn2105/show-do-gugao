# -*- mode: python ; coding: utf-8 -*-

import os
from PyInstaller.utils.hooks import collect_all

# Coleta todos os binários, dados e imports ocultos do PySide6
pyside6_datas, pyside6_binaries, pyside6_hiddenimports = collect_all('PySide6')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=pyside6_binaries,
    datas=[
        ('assets/images/*', 'assets/images'),
        ('assets/sounds/*.mp3', 'assets/sounds'),
        ('assets/sounds/voice/*', 'assets/sounds/voice'),
        ('data/questions.json', 'data'),
    ] + pyside6_datas,
    hiddenimports=['pygame'] + pyside6_hiddenimports,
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
    name='Show do Gugao',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=os.path.join(os.environ.get('TEMP', 'C:\\Temp'), 'ShowDoGugao'),
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
