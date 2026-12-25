"""Auto-detection & headless automation scripts for Blender, Sollumz, CodeWalker, and texconv."""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import TOOLS_DIR, load_settings


def _first_existing(paths: List[Path]) -> str:
    for p in paths:
        if p.exists():
            return str(p)
    return ""


def detect_external_tools(settings: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Detect Blender, Sollumz addon, CodeWalker.Core.dll, texconv.exe, and .NET runtime."""
    cfg = settings or load_settings()
    sys_name = platform.system()

    # 1) Blender
    blender_path = cfg.get("blender_path", "").strip()
    if not blender_path or not Path(blender_path).exists():
        found = shutil.which("blender")
        if found:
            blender_path = found
        elif sys_name == "Windows":
            candidates: List[Path] = []
            for base in (Path("C:/Program Files/Blender Foundation"), Path("C:/Program Files (x86)/Blender Foundation")):
                if base.exists():
                    for bdir in sorted(base.glob("Blender*"), reverse=True):
                        candidates.append(bdir / "blender.exe")
            blender_path = _first_existing(candidates)
        elif sys_name == "Darwin":
            blender_path = _first_existing([Path("/Applications/Blender.app/Contents/MacOS/Blender")])
        else:
            blender_path = _first_existing([Path("/usr/bin/blender"), Path("/snap/bin/blender")])

    blender_version = ""
    if blender_path and Path(blender_path).exists():
        try:
            res = subprocess.run([blender_path, "--version"], capture_output=True, text=True, timeout=6)
            first_line = (res.stdout or "").splitlines()[0] if res.stdout else ""
            blender_version = first_line.strip()
        except Exception:
            blender_version = "Detected"

    # 2) Sollumz addon inside Blender addons folders
    sollumz_path = cfg.get("sollumz_path", "").strip()
    if not sollumz_path or not Path(sollumz_path).exists():
        sollumz_candidates: List[Path] = []
        if sys_name == "Windows":
            appdata = Path(os.environ.get("APPDATA", ""))
            blender_cfg = appdata / "Blender Foundation" / "Blender"
            if blender_cfg.exists():
                for vdir in sorted(blender_cfg.glob("*"), reverse=True):
                    sollumz_candidates.extend([
                        vdir / "scripts" / "addons" / "Sollumz",
                        vdir / "scripts" / "addons" / "sollumz",
                        vdir / "extensions" / "user_default" / "sollumz",
                    ])
        else:
            home = Path.home()
            linux_cfg = home / ".config" / "blender"
            if linux_cfg.exists():
                for vdir in sorted(linux_cfg.glob("*"), reverse=True):
                    sollumz_candidates.extend([
                        vdir / "scripts" / "addons" / "Sollumz",
                        vdir / "scripts" / "addons" / "sollumz",
                    ])
        sollumz_path = _first_existing(sollumz_candidates)

    # 3) CodeWalker.Core.dll
    cw_dir = cfg.get("codewalker_dir", "").strip()
    cw_dll = ""
    if cw_dir and Path(cw_dir).exists():
        candidate = Path(cw_dir) / "CodeWalker.Core.dll"
        if candidate.exists():
            cw_dll = str(candidate)
    if not cw_dll and sys_name == "Windows":
        cw_candidates = [
            Path("C:/CodeWalker/CodeWalker.Core.dll"),
            Path("C:/Program Files/CodeWalker/CodeWalker.Core.dll"),
            Path(os.environ.get("LOCALAPPDATA", "")) / "CodeWalker" / "CodeWalker.Core.dll",
            Path.home() / "Desktop" / "CodeWalker" / "CodeWalker.Core.dll",
            Path.home() / "Downloads" / "CodeWalker" / "CodeWalker.Core.dll",
        ]
        cw_dll = _first_existing(cw_candidates)
        if cw_dll:
            cw_dir = str(Path(cw_dll).parent)

    # 4) texconv.exe
    texconv_path = cfg.get("texconv_path", "").strip()
    if not texconv_path or not Path(texconv_path).exists():
        found_tc = shutil.which("texconv") or shutil.which("texconv.exe")
        if found_tc:
            texconv_path = found_tc
        else:
            texconv_path = _first_existing([
                TOOLS_DIR / "texconv.exe",
                Path("C:/Tools/texconv.exe"),
            ])

    # 5) dotnet CLI
    dotnet_path = shutil.which("dotnet") or ""

    has_blender = bool(blender_path and Path(blender_path).exists())
    has_sollumz = bool(sollumz_path and Path(sollumz_path).exists())
    has_cw = bool(cw_dll and Path(cw_dll).exists())
    has_texconv = bool(texconv_path and Path(texconv_path).exists())

    full_auto = has_blender and has_sollumz and has_cw
    return {
        "mode": "full_auto" if full_auto else ("blender_ready" if has_blender else "package_and_scripts"),
        "blender": {
            "found": has_blender,
            "path": blender_path,
            "version": blender_version,
            "url": "https://www.blender.org/download/",
        },
        "sollumz": {
            "found": has_sollumz,
            "path": sollumz_path,
            "url": "https://github.com/Sollumz/Sollumz/releases",
        },
        "codewalker": {
            "found": has_cw,
            "dir": cw_dir,
            "dll": cw_dll,
            "url": "https://github.com/dexyfex/CodeWalker/releases",
        },
        "texconv": {
            "found": has_texconv,
            "path": texconv_path,
            "url": "https://github.com/microsoft/DirectXTex/releases",
        },
        "dotnet": {
            "found": bool(dotnet_path),
            "path": dotnet_path,
        },
    }


def write_blender_convert_script(
    script_path: Path,
    source_file: Path,
    stream_dir: Path,
    spawn_name: str,
    part_overrides: Dict[str, str],
    scale_factor: float = 1.0,
    rotate_z_deg: float = 0.0,
    lod_decimate_ratio: float = 0.55,
) -> Path:
    """Generate a standalone Blender 3.6/4.x Python script that:
    - Imports .blend/.fbx/.obj/.glb/.gltf/.dae/.stl
    - Applies transforms, scales, aligns to GTA V (+Y forward, +Z up)
    - Builds GTA V vehicle armature/bone hierarchy from part mapping
    - Saves a Sollumz-ready <spawn_name>_ready.blend
    - Exports <spawn_name>.yft.xml and <spawn_name>_hi.yft.xml if Sollumz is enabled
    """
    config_payload = {
        "source_file": str(source_file.resolve()),
        "stream_dir": str(stream_dir.resolve()),
        "spawn_name": spawn_name,
        "part_overrides": part_overrides,
        "scale_factor": float(scale_factor),
        "rotate_z_deg": float(rotate_z_deg),
        "lod_decimate_ratio": float(lod_decimate_ratio),
    }

    code = f'''# -*- coding: utf-8 -*-
"""
Auto-generated by FiveM Car Studio
Runs in Blender 3.6 / 4.x (headless or interactive):
    blender --background --python blender_convert.py
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

CONFIG = json.loads({json.dumps(json.dumps(config_payload, ensure_ascii=False))})

SOURCE_FILE = Path(CONFIG["source_file"])
STREAM_DIR = Path(CONFIG["stream_dir"])
SPAWN_NAME = CONFIG["spawn_name"]
PART_OVERRIDES = CONFIG["part_overrides"]
SCALE_FACTOR = CONFIG["scale_factor"]
ROTATE_Z_DEG = CONFIG["rotate_z_deg"]
LOD_RATIO = CONFIG["lod_decimate_ratio"]

STREAM_DIR.mkdir(parents=True, exist_ok=True)


def log(msg):
    print(f"[FiveMCarStudio][Blender] {{msg}}", flush=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_source(path: Path):
    ext = path.suffix.lower()
    log(f"Importing {{path.name}} ({{ext}})")
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(path))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(path))
    elif ext == ".obj":
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=str(path))
        else:
            bpy.ops.import_scene.obj(filepath=str(path))
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(path))
    elif ext == ".dae":
        bpy.ops.wm.collada_import(filepath=str(path))
    elif ext == ".stl":
        if hasattr(bpy.ops.wm, "stl_import"):
            bpy.ops.wm.stl_import(filepath=str(path))
        else:
            bpy.ops.import_mesh.stl(filepath=str(path))
    else:
        raise RuntimeError(f"Unsupported format: {{ext}}")


def normalize_scene():
    mesh_objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not mesh_objs:
        raise RuntimeError("No mesh objects found in imported file.")

    bpy.ops.object.select_all(action="DESELECT")
    for obj in mesh_objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_objs[0]

    # Apply scale & rotation
    if abs(SCALE_FACTOR - 1.0) > 1e-4 or abs(ROTATE_Z_DEG) > 1e-3:
        for obj in mesh_objs:
            obj.scale = obj.scale * SCALE_FACTOR
            obj.rotation_euler[2] += math.radians(ROTATE_Z_DEG)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Compute combined bounds & ground wheels to Z=0 centered on XY
    min_co = Vector((1e9, 1e9, 1e9))
    max_co = Vector((-1e9, -1e9, -1e9))
    for obj in mesh_objs:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            min_co.x = min(min_co.x, wc.x)
            min_co.y = min(min_co.y, wc.y)
            min_co.z = min(min_co.z, wc.z)
            max_co.x = max(max_co.x, wc.x)
            max_co.y = max(max_co.y, wc.y)
            max_co.z = max(max_co.z, wc.z)

    offset = Vector((-(min_co.x + max_co.x) * 0.5, -(min_co.y + max_co.y) * 0.5, -min_co.z))
    for obj in mesh_objs:
        obj.location += offset
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    log(f"Normalized {{len(mesh_objs)}} mesh objects. Size: {{max_co - min_co}}")
    return mesh_objs


def build_vehicle_hierarchy(mesh_objs):
    # Create root empty/armature matching GTA V vehicle fragment naming
    arm_data = bpy.data.armatures.new(f"{{SPAWN_NAME}}_skel")
    arm_obj = bpy.data.objects.new(f"{{SPAWN_NAME}}", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    chassis_bone = arm_data.edit_bones.new("chassis")
    chassis_bone.head = (0.0, 0.0, 0.5)
    chassis_bone.tail = (0.0, 0.5, 0.5)

    created_bones = {{"chassis"}}
    for obj in mesh_objs:
        gta_part = PART_OVERRIDES.get(obj.name, "chassis")
        if gta_part == "ignore":
            obj.hide_viewport = True
            obj.hide_render = True
            continue
        if gta_part not in created_bones:
            b = arm_data.edit_bones.new(gta_part)
            center = sum((obj.matrix_world @ Vector(c) for c in obj.bound_box), Vector()) / 8.0
            b.head = center
            b.tail = center + Vector((0.0, 0.15, 0.0))
            b.parent = chassis_bone
            created_bones.add(gta_part)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Parent meshes to armature / assign vertex groups
    for obj in mesh_objs:
        gta_part = PART_OVERRIDES.get(obj.name, "chassis")
        if gta_part == "ignore":
            continue
        obj.parent = arm_obj
        vg = obj.vertex_groups.get(gta_part) or obj.vertex_groups.new(name=gta_part)
        vert_indices = [v.index for v in obj.data.vertices]
        if vert_indices:
            vg.add(vert_indices, 1.0, "REPLACE")
        obj.name = f"{{gta_part}}__{{obj.name}}" if gta_part != obj.name else gta_part

    log(f"Created GTA V skeleton with {{len(created_bones)}} bones.")
    return arm_obj


def try_enable_sollumz():
    for addon_name in ("Sollumz", "sollumz", "bl_ext.user_default.sollumz"):
        try:
            bpy.ops.preferences.addon_enable(module=addon_name)
            log(f"Enabled Sollumz addon: {{addon_name}}")
            return True
        except Exception:
            continue
    return False


def create_lod_copy(mesh_objs, suffix="_low"):
    if not (0.1 < LOD_RATIO < 0.99):
        return
    for obj in mesh_objs:
        if PART_OVERRIDES.get(obj.name, "chassis") == "ignore":
            continue
        if len(obj.data.polygons) < 400:
            continue
        mod = obj.modifiers.new(name="FiveM_LOD_Decimate", type="DECIMATE")
        mod.ratio = LOD_RATIO
        log(f"Prepared LOD decimate ({{LOD_RATIO:.2f}}) modifier on {{obj.name}}")


def main():
    if SOURCE_FILE.suffix.lower() != ".blend":
        clear_scene()
    import_source(SOURCE_FILE)
    mesh_objs = normalize_scene()
    arm_obj = build_vehicle_hierarchy(mesh_objs)

    ready_blend = STREAM_DIR / f"{{SPAWN_NAME}}_ready.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(ready_blend))
    log(f"Saved rigged project: {{ready_blend}}")

    sollumz_ok = try_enable_sollumz()
    if sollumz_ok:
        try:
            if hasattr(arm_obj, "sollum_type"):
                arm_obj.sollum_type = "sollumz_fragment"
            bpy.ops.object.select_all(action="DESELECT")
            arm_obj.select_set(True)
            bpy.context.view_layer.objects.active = arm_obj
            if hasattr(bpy.ops, "sollumz") and hasattr(bpy.ops.sollumz, "export_assets"):
                bpy.ops.sollumz.export_assets(directory=str(STREAM_DIR), direct_export=True)
                log("Exported CodeWalker XML via Sollumz!")
            else:
                log("Sollumz loaded, please click Export in Sollumz panel using saved _ready.blend.")
        except Exception as exc:
            log(f"Sollumz export note: {{exc}}")
    else:
        log("Sollumz addon not detected — _ready.blend saved for 1-click export after installing Sollumz.")


if __name__ == "__main__":
    main()
'''
    script_path.write_text(code, encoding="utf-8")
    return script_path


def write_auto_convert_bat(
    resource_dir: Path,
    spawn_name: str,
    blender_path: str = "",
    codewalker_dir: str = "",
) -> Path:
    """Write a Windows double-click batch script to complete Blender+Sollumz+CodeWalker conversion."""
    blender_exe = blender_path or "blender"
    cw_dir = codewalker_dir or r"C:\CodeWalker"
    bat_content = f"""@echo off
chcp 65001 >nul
title FiveM Car Studio — Auto Convert ({spawn_name})
echo ============================================================
echo   FiveM Car Studio — Full Binary Conversion Pipeline
echo   Vehicle: {spawn_name}
echo ============================================================
echo.

set "BLENDER={blender_exe}"
set "CW_DIR={cw_dir}"
set "SCRIPT_DIR=%~dp0"

echo [1/2] Running Blender headless rig & Sollumz XML export...
if exist "%BLENDER%" (
    "%BLENDER%" --background --python "%SCRIPT_DIR%blender_convert.py"
) else (
    where blender >nul 2>nul
    if %errorlevel%==0 (
        blender --background --python "%SCRIPT_DIR%blender_convert.py"
    ) else (
        echo [WARNING] Blender not found at "%BLENDER%".
        echo Install Blender from https://www.blender.org/download/
    )
)

echo.
echo [2/2] Compiling CodeWalker XML (.yft.xml / .ytd.xml) to binary (.yft / .ytd)...
if exist "%SCRIPT_DIR%cw_compiler\\compile.bat" (
    call "%SCRIPT_DIR%cw_compiler\\compile.bat" "%SCRIPT_DIR%stream" "%CW_DIR%"
) else (
    echo [INFO] Open CodeWalker RPF Explorer and import the files inside "%SCRIPT_DIR%stream".
)

echo.
echo Done! Copy this folder into resources\\[cars]\\{spawn_name} and add: ensure {spawn_name}
pause
"""
    bat_path = resource_dir / "Run_Auto_Convert.bat"
    bat_path.write_text(bat_content, encoding="utf-8")
    return bat_path


def run_blender_headless(blender_path: str, script_path: Path, timeout: int = 120) -> Dict[str, Any]:
    """Run Blender headless script if available, returning returncode and log output."""
    if not blender_path or not Path(blender_path).exists():
        return {"ok": False, "reason": "blender_missing", "output": ""}
    try:
        res = subprocess.run(
            [blender_path, "--background", "--python", str(script_path)],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = (res.stdout or "") + "\n" + (res.stderr or "")
        return {
            "ok": res.returncode == 0,
            "returncode": res.returncode,
            "output": out[-3000:],
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "reason": "timeout", "output": "Blender conversion timed out."}
    except Exception as exc:
        return {"ok": False, "reason": "error", "output": str(exc)}
