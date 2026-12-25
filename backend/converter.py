"""Main conversion pipeline orchestrator turning a 3D car into a FiveM add-on resource + ZIP."""

from __future__ import annotations

import shutil
import subprocess
import time
import zipfile
from pathlib import Path
from typing import Any, Dict, List

from .blender_bridge import (
    detect_external_tools,
    run_blender_headless,
    write_auto_convert_bat,
    write_blender_convert_script,
)
from .config import OUTPUTS_DIR, TOOLS_DIR, load_settings
from .mesh_parser import parse_model_file
from .meta_generator import sanitize_spawn_name, write_fivem_meta_files
from .texture_engine import process_textures_and_ytd
from .validator import validate_fivem_resource
from .xml_exporter import generate_yft_xml_blueprint


def _zip_directory(src_dir: Path, zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for file_path in sorted(src_dir.rglob("*")):
            if file_path.is_file():
                arcname = f"{src_dir.name}/{file_path.relative_to(src_dir).as_posix()}"
                zf.write(file_path, arcname)


def run_conversion(payload: Dict[str, Any]) -> Dict[str, Any]:
    t0 = time.time()
    logs: List[Dict[str, str]] = []

    def log(level: str, msg_ar: str, msg_en: str) -> None:
        logs.append({
            "time": time.strftime("%H:%M:%S"),
            "level": level,
            "ar": msg_ar,
            "en": msg_en,
        })

    settings = load_settings()
    tools = detect_external_tools(settings)

    source_path = Path(payload["file_path"])
    if not source_path.exists():
        raise FileNotFoundError(f"Source 3D file not found: {source_path}")

    spawn_name = sanitize_spawn_name(payload.get("spawn_name") or source_path.stem)
    display_name = (payload.get("display_name") or spawn_name.upper()).strip()
    make_name = (payload.get("make_name") or "CUSTOM").strip()
    author = (payload.get("author") or "FiveM Car Studio").strip()
    preset_key = (payload.get("preset") or "SPORT").upper()
    audio_hash = (payload.get("audio_hash") or "").strip()
    handling_overrides = payload.get("handling") or {}
    part_overrides: Dict[str, str] = payload.get("part_overrides") or {}
    scale_factor = float(payload.get("scale_factor") or 1.0)
    rotate_z_deg = float(payload.get("rotate_z_deg") or 0.0)
    max_tex_size = int(payload.get("max_tex_size") or settings.get("default_texture_size", 1024))
    lod_ratio = float(payload.get("lod_ratio") or 0.55)
    create_zip = bool(payload.get("create_zip", True))

    # Prepare output folder cleanly
    out_root = Path(settings.get("default_output_dir") or OUTPUTS_DIR)
    out_root.mkdir(parents=True, exist_ok=True)
    resource_dir = out_root / spawn_name
    if resource_dir.exists():
        shutil.rmtree(resource_dir)
    stream_dir = resource_dir / "stream"
    stream_dir.mkdir(parents=True, exist_ok=True)

    log("info", f"بدء تحويل السيارة: {source_path.name} ← {spawn_name}", f"Starting conversion: {source_path.name} -> {spawn_name}")

    # Step 1: Parse 3D model
    model = parse_model_file(source_path)
    detected_gta_parts: List[str] = []
    for p in model.parts:
        assigned = part_overrides.get(p.name, p.gta_part)
        if assigned != "ignore":
            detected_gta_parts.append(assigned)
    if model.parts:
        log(
            "ok",
            f"تم تحليل المجسم ({model.total_triangles:,} مثلث، {len(model.parts)} قطعة).",
            f"Parsed 3D mesh ({model.total_triangles:,} tris, {len(model.parts)} parts).",
        )
    else:
        log(
            "warn",
            "تم استلام ملف ثنائي (.blend/.fbx) — سيتم تمريره إلى سكربت Blender التلقائي.",
            "Binary .blend/.fbx detected — queued for headless Blender automation script.",
        )

    # Step 2: Process textures & generate .dds + .ytd.xml
    tex_info = process_textures_and_ytd(
        model=model,
        spawn_name=spawn_name,
        stream_dir=stream_dir,
        max_tex_size=max_tex_size,
        texconv_path=tools["texconv"]["path"] if tools["texconv"]["found"] else "",
    )
    log(
        "ok",
        f"تم تجهيز {tex_info['count']} خامة DDS ({tex_info['total_mb']} MB) وإنشاء {spawn_name}.ytd.xml.",
        f"Processed {tex_info['count']} DDS textures ({tex_info['total_mb']} MB) and {spawn_name}.ytd.xml.",
    )

    # Step 3: Generate .yft.xml Fragment blueprint
    tex_names = [it["name"] for it in tex_info["items"]]
    yft_xml_path = generate_yft_xml_blueprint(
        model=model,
        spawn_name=spawn_name,
        stream_dir=stream_dir,
        part_overrides=part_overrides,
        scale_factor=scale_factor,
        rotate_z_deg=rotate_z_deg,
        texture_names=tex_names,
    )
    log(
        "ok",
        f"تم إنشاء مخطط العظام والهيكل {Path(yft_xml_path).name}.",
        f"Generated Fragment skeleton blueprint {Path(yft_xml_path).name}.",
    )

    # Step 4: Write Blender + Sollumz script & Windows auto-convert launcher
    script_path = write_blender_convert_script(
        script_path=resource_dir / "blender_convert.py",
        source_file=source_path,
        stream_dir=stream_dir,
        spawn_name=spawn_name,
        part_overrides=part_overrides,
        scale_factor=scale_factor,
        rotate_z_deg=rotate_z_deg,
        lod_decimate_ratio=lod_ratio,
    )
    # Bundle CodeWalker C# compiler helper inside resource folder for portability
    cw_src = TOOLS_DIR / "cw_compiler"
    if cw_src.exists():
        shutil.copytree(cw_src, resource_dir / "cw_compiler", dirs_exist_ok=True)
    # Also copy original 3D model path reference note or small copy if needed?
    # Better: keep script pointing to absolute path + also copy source into _source/ if <= 60 MB
    if source_path.stat().st_size <= 60 * 1024 * 1024:
        src_copy_dir = resource_dir / "_source"
        src_copy_dir.mkdir(exist_ok=True)
        shutil.copy2(source_path, src_copy_dir / source_path.name)
        # Copy matching .mtl and sidecar textures for .obj
        if source_path.suffix.lower() == ".obj":
            for sidecar in source_path.parent.glob("*"):
                if sidecar.suffix.lower() in (".mtl", ".png", ".jpg", ".jpeg", ".tga") and sidecar.stat().st_size <= 20 * 1024 * 1024:
                    shutil.copy2(sidecar, src_copy_dir / sidecar.name)
        # Update script so it works even after moving the resource folder to another PC
        write_blender_convert_script(
            script_path=script_path,
            source_file=src_copy_dir / source_path.name,
            stream_dir=stream_dir,
            spawn_name=spawn_name,
            part_overrides=part_overrides,
            scale_factor=scale_factor,
            rotate_z_deg=rotate_z_deg,
            lod_decimate_ratio=lod_ratio,
        )

    write_auto_convert_bat(
        resource_dir=resource_dir,
        spawn_name=spawn_name,
        blender_path=tools["blender"]["path"],
        codewalker_dir=tools["codewalker"]["dir"],
    )
    log(
        "ok",
        "تم إنشاء سكربت الأتمتة blender_convert.py وأداة التشغيل Run_Auto_Convert.bat.",
        "Created blender_convert.py and portable Run_Auto_Convert.bat.",
    )

    # Step 5: Optional live Blender execution if installed and enabled
    blender_ran = False
    if settings.get("auto_run_blender", True) and tools["blender"]["found"]:
        log("info", "تم العثور على Blender — جارٍ تشغيل التجهيز التلقائي...", "Blender found — executing headless auto-rig...")
        bres = run_blender_headless(tools["blender"]["path"], script_path)
        blender_ran = bres.get("ok", False)
        if blender_ran:
            log("ok", "نجح تجهيز Blender وإنتاج ملف _ready.blend!", "Blender headless auto-rig completed successfully!")
        else:
            log("warn", f"تنبيه من Blender: {bres.get('reason', 'check log')}", f"Blender note: {bres.get('reason', 'check log')}")
    else:
        log(
            "info",
            "Blender غير مثبت حالياً — تم تجهيز الحزمة الكاملة والسكربت للتشغيل بضغطة زر على Windows.",
            "Blender not detected — full resource & 1-click Windows conversion scripts packaged.",
        )

    # Step 6: Optional live CodeWalker binary compile on Windows if DLL + dotnet are present
    cw_compiled = False
    if settings.get("auto_run_codewalker", True) and tools["codewalker"]["found"] and tools["dotnet"]["found"]:
        log("info", "تم العثور على CodeWalker.Core.dll — جارٍ تحويل XML إلى ملفات ثنائية .yft/.ytd...", "CodeWalker.Core.dll found — compiling binary .yft/.ytd...")
        csproj = resource_dir / "cw_compiler" / "CodeWalkerCompiler.csproj"
        if csproj.exists():
            try:
                cres = subprocess.run(
                    [
                        tools["dotnet"]["path"],
                        "run", "-c", "Release",
                        f"-p:CodeWalkerDir={tools['codewalker']['dir']}",
                        "--", str(stream_dir),
                    ],
                    cwd=str(csproj.parent),
                    capture_output=True,
                    text=True,
                    timeout=90,
                )
                cw_compiled = cres.returncode == 0
                if cw_compiled:
                    log("ok", "تم تصدير ملفات .yft و .ytd الثنائية بنجاح!", "Compiled binary .yft and .ytd successfully!")
                else:
                    log("warn", "تعذر إكمال التحويل الثنائي عبر CodeWalker — راجع المسار أو افتح XML في CodeWalker.", "CodeWalker compile reported an error — XML files remain ready.")
            except Exception as exc:
                log("warn", f"خطأ أثناء تشغيل CodeWalkerCompiler: {exc}", f"CodeWalkerCompiler error: {exc}")

    # Step 7: Write FiveM fxmanifest.lua & meta XMLs
    has_yft = (stream_dir / f"{spawn_name}.yft").exists()
    has_ytd = (stream_dir / f"{spawn_name}.ytd").exists()
    meta_paths = write_fivem_meta_files(
        resource_dir=resource_dir,
        spawn_name=spawn_name,
        display_name=display_name,
        make_name=make_name,
        author=author,
        preset_key=preset_key,
        handling_overrides=handling_overrides,
        audio_hash=audio_hash,
        has_binary_yft=has_yft,
        has_binary_ytd=has_ytd,
    )
    log(
        "ok",
        "تم توليد fxmanifest.lua و vehicles.meta و handling.meta و carvariations.meta و carcols.meta.",
        "Generated fxmanifest.lua, vehicles.meta, handling.meta, carvariations.meta, carcols.meta.",
    )

    # Step 8: Validate entire resource
    validation = validate_fivem_resource(
        resource_dir=resource_dir,
        spawn_name=spawn_name,
        total_triangles=model.total_triangles,
        detected_parts=list(set(detected_gta_parts)),
        textures_mb=tex_info["total_mb"],
    )
    log(
        "ok" if validation["ok"] else "warn",
        f"اكتمل الفحص التلقائي ({validation['passedCount']} ناجح).",
        f"Validation complete ({validation['passedCount']} checks passed).",
    )

    # Step 9: List generated files
    files_list = []
    for f in sorted(resource_dir.rglob("*")):
        if f.is_file():
            files_list.append({
                "path": f.relative_to(resource_dir).as_posix(),
                "size_kb": round(f.stat().st_size / 1024, 1),
            })

    # Step 10: Create ZIP archive
    zip_filename = ""
    zip_path_str = ""
    if create_zip:
        zip_filename = f"{spawn_name}_fivem.zip"
        zip_path = out_root / zip_filename
        _zip_directory(resource_dir, zip_path)
        zip_path_str = str(zip_path)
        log(
            "ok",
            f"تم ضغط حزمة FiveM الجاهزة: {zip_filename} ({round(zip_path.stat().st_size / 1024, 1)} KB).",
            f"Packaged FiveM archive: {zip_filename} ({round(zip_path.stat().st_size / 1024, 1)} KB).",
        )

    elapsed = round(time.time() - t0, 2)
    return {
        "ok": True,
        "spawnName": spawn_name,
        "displayName": display_name,
        "preset": preset_key,
        "resourceDir": str(resource_dir),
        "zipFileName": zip_filename,
        "zipDownloadUrl": f"/api/download/{zip_filename}" if zip_filename else "",
        "zipPath": zip_path_str,
        "ensureCommand": f"ensure {spawn_name}",
        "spawnCommand": f"/car {spawn_name}",
        "elapsedSec": elapsed,
        "mode": tools["mode"],
        "blenderRan": blender_ran,
        "codewalkerCompiled": cw_compiled,
        "textures": tex_info,
        "metaFiles": meta_paths,
        "validation": validation,
        "files": files_list,
        "logs": logs,
    }
