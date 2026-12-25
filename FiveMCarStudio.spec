# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for FiveM Car Studio Windows executable (.exe)."""

from pathlib import Path
from PyInstaller.utils.hooks import collect_all, collect_submodules

block_cipher = None
ROOT = Path(SPECPATH)

datas = [
    (str(ROOT / "frontend"), "frontend"),
    (str(ROOT / "tools"), "tools"),
]
binaries = []
hiddenimports = [
    "server",
    "backend",
    "backend.config",
    "backend.mesh_parser",
    "backend.texture_engine",
    "backend.meta_generator",
    "backend.xml_exporter",
    "backend.blender_bridge",
    "backend.validator",
    "backend.converter",
    "backend.sample_car",
    "uvicorn.logging",
    "uvicorn.loops",
    "uvicorn.loops.auto",
    "uvicorn.protocols",
    "uvicorn.protocols.http",
    "uvicorn.protocols.http.auto",
    "uvicorn.protocols.http.h11_impl",
    "uvicorn.protocols.websockets",
    "uvicorn.protocols.websockets.auto",
    "uvicorn.lifespan",
    "uvicorn.lifespan.on",
    "multipart",
    "multipart.multipart",
    "python_multipart",
]

for pkg in ("uvicorn", "fastapi", "starlette", "anyio"):
    hiddenimports += collect_submodules(pkg)

for _opt_pkg in ("webview", "pythonnet", "clr_loader", "proxy_tools", "bottle"):
    try:
        w_datas, w_bins, w_hidden = collect_all(_opt_pkg)
        datas += w_datas
        binaries += w_bins
        hiddenimports += w_hidden
    except Exception:
        pass

icon_file = ROOT / "frontend" / "icon.ico"

a = Analysis(
    [str(ROOT / "desktop_app.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=list(dict.fromkeys(hiddenimports)),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "pytest", "scipy"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="FiveMCarStudio",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(icon_file) if icon_file.exists() else None,
)
