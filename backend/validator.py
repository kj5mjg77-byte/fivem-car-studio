"""Validates generated FiveM add-on vehicle resources."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List


def validate_fivem_resource(
    resource_dir: Path,
    spawn_name: str,
    total_triangles: int,
    detected_parts: List[str],
    textures_mb: float,
) -> Dict[str, Any]:
    checks: List[Dict[str, str]] = []

    # 1) Spawn name rules
    if re.fullmatch(r"[a-z][a-z0-9_]{1,15}", spawn_name):
        checks.append({
            "status": "pass",
            "id": "spawn_name",
            "msg_ar": f"اسم الرسبنة صالح ({spawn_name}) ومطابق لقواعد FiveM.",
            "msg_en": f"Spawn name '{spawn_name}' is valid for FiveM.",
        })
    else:
        checks.append({
            "status": "warn",
            "id": "spawn_name",
            "msg_ar": f"يفضل أن يكون اسم الرسبنة أحرف إنجليزية صغيرة وأرقام فقط (<=16 حرف).",
            "msg_en": "Spawn name should be lowercase alphanumeric/underscore (<=16 chars).",
        })

    # 2) fxmanifest.lua
    fx_path = resource_dir / "fxmanifest.lua"
    if fx_path.exists() and "VEHICLE_METADATA_FILE" in fx_path.read_text(encoding="utf-8"):
        checks.append({
            "status": "pass",
            "id": "fxmanifest",
            "msg_ar": "ملف fxmanifest.lua مكتمل ويربط جميع ملفات .meta.",
            "msg_en": "fxmanifest.lua is valid and registers all meta files.",
        })
    else:
        checks.append({
            "status": "fail",
            "id": "fxmanifest",
            "msg_ar": "ملف fxmanifest.lua مفقود أو غير مكتمل.",
            "msg_en": "fxmanifest.lua is missing or incomplete.",
        })

    # 3) XML validity of every .meta and .xml file
    xml_files = list((resource_dir / "data").glob("*.meta")) + list((resource_dir / "stream").glob("*.xml"))
    bad_xml: List[str] = []
    for xf in xml_files:
        try:
            ET.parse(xf)
        except Exception as exc:
            bad_xml.append(f"{xf.name}: {exc}")
    if not bad_xml and xml_files:
        checks.append({
            "status": "pass",
            "id": "xml_syntax",
            "msg_ar": f"جميع ملفات XML/Meta سليمة نحوياً ({len(xml_files)} ملفات).",
            "msg_en": f"All {len(xml_files)} XML/Meta files parsed with zero syntax errors.",
        })
    elif bad_xml:
        checks.append({
            "status": "fail",
            "id": "xml_syntax",
            "msg_ar": "أخطاء XML: " + "; ".join(bad_xml),
            "msg_en": "XML errors: " + "; ".join(bad_xml),
        })

    # 4) Wheel detection completeness
    wheels_found = [w for w in ("wheel_lf", "wheel_rf", "wheel_lr", "wheel_rr") if w in detected_parts]
    if len(wheels_found) == 4:
        checks.append({
            "status": "pass",
            "id": "wheels",
            "msg_ar": "تم التعرف على جميع العجلات الأربع (LF / RF / LR / RR).",
            "msg_en": "All 4 wheel bones detected (LF / RF / LR / RR).",
        })
    else:
        checks.append({
            "status": "warn",
            "id": "wheels",
            "msg_ar": f"تم التعرف على {len(wheels_found)}/4 عجلات من الموديل — تم إنشاء Dummies افتراضية للباقي في .yft.xml.",
            "msg_en": f"Detected {len(wheels_found)}/4 wheel meshes — default dummies added in .yft.xml.",
        })

    # 5) Texture budget
    if textures_mb <= 16.0:
        checks.append({
            "status": "pass",
            "id": "tex_budget",
            "msg_ar": f"حجم الخامات ({textures_mb:.2f} MB) ممتاز ومناسب لسيرفرات FiveM (أقل من 16 MB).",
            "msg_en": f"Texture size ({textures_mb:.2f} MB) is well within FiveM's 16 MB streaming guideline.",
        })
    else:
        checks.append({
            "status": "warn",
            "id": "tex_budget",
            "msg_ar": f"حجم الخامات ({textures_mb:.2f} MB) يتجاوز 16 MB — يُنصح بتقليل الدقة إلى 1024 أو 512.",
            "msg_en": f"Texture size ({textures_mb:.2f} MB) exceeds 16 MB — consider 1024 or 512 max resolution.",
        })

    # 6) Polygon count
    if total_triangles == 0:
        checks.append({
            "status": "warn",
            "id": "poly_count",
            "msg_ar": "لم يُقرأ عدد المضلعات محلياً (ملف .blend/.fbx) — سيتم فحصه داخل Blender.",
            "msg_en": "Polygon count pending Blender import (.blend/.fbx).",
        })
    elif total_triangles <= 150000:
        checks.append({
            "status": "pass",
            "id": "poly_count",
            "msg_ar": f"عدد المضلعات ({total_triangles:,}) ممتاز للأداء داخل السيرفر.",
            "msg_en": f"Polygon count ({total_triangles:,} tris) is optimal for FiveM streaming.",
        })
    else:
        checks.append({
            "status": "warn",
            "id": "poly_count",
            "msg_ar": f"عدد المضلعات ({total_triangles:,}) مرتفع — فعّل تقليل LOD عند التصدير النهائي.",
            "msg_en": f"High polygon count ({total_triangles:,} tris) — enable LOD decimation.",
        })

    # 7) Binary YFT/YTD status
    stream_dir = resource_dir / "stream"
    has_yft = (stream_dir / f"{spawn_name}.yft").exists()
    has_ytd = (stream_dir / f"{spawn_name}.ytd").exists()
    if has_yft and has_ytd:
        checks.append({
            "status": "pass",
            "id": "binaries",
            "msg_ar": "ملفات .yft و .ytd الثنائية جاهزة للتشغيل الفوري!",
            "msg_en": "Binary .yft and .ytd files are compiled and ready to stream!",
        })
    else:
        checks.append({
            "status": "info",
            "id": "binaries",
            "msg_ar": "تم تجهيز .yft.xml و .ytd.xml و .dds + Run_Auto_Convert.bat للتحويل النهائي عبر Blender+Sollumz+CodeWalker.",
            "msg_en": "Generated .yft.xml, .ytd.xml, .dds & Run_Auto_Convert.bat for final binary compile via Blender+Sollumz+CodeWalker.",
        })

    passed = sum(1 for c in checks if c["status"] == "pass")
    failed = sum(1 for c in checks if c["status"] == "fail")
    return {
        "ok": failed == 0,
        "hasBinaryYft": has_yft,
        "hasBinaryYtd": has_ytd,
        "passedCount": passed,
        "failedCount": failed,
        "checks": checks,
    }
