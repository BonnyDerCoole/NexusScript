# -*- mode: python ; coding: utf-8 -*-
a = Analysis(
    ['src/nexus.py'],
    pathex=['src'],
    binaries=[],
    datas=[('src/examples', 'examples'), ('src/docs', 'docs'), ('src/block_editor.html', '.')],
    hiddenimports=['nexus_core', 'wish_flow', 'transpiler', 'packages', 'progress', 'nexus_ki'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='NexusScript',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
)