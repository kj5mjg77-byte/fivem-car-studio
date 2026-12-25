"""CodeWalker/Sollumz-compatible .yft.xml Fragment blueprint generator.
Builds the GTA V vehicle skeleton hierarchy, wheel/body bounds, and normalized geometry metadata.
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

from .mesh_parser import MeshPart, ParsedModel


def _indent_xml(elem: ET.Element, level: int = 0) -> None:
    i = "\n" + level * "  "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        if not elem.tail or not elem.tail.strip():
            elem.tail = i
        for child in elem:
            _indent_xml(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = i
    elif level and (not elem.tail or not elem.tail.strip()):
        elem.tail = i


def _transform_vert(
    v: Tuple[float, float, float],
    center: Tuple[float, float, float],
    scale: float,
    rotate_z_deg: float,
) -> Tuple[float, float, float]:
    x = (v[0] - center[0]) * scale
    y = (v[1] - center[1]) * scale
    z = (v[2] - center[2]) * scale
    if abs(rotate_z_deg) > 1e-4:
        rad = math.radians(rotate_z_deg)
        c, s = math.cos(rad), math.sin(rad)
        x, y = x * c - y * s, x * s + y * c
    return (x, y, z)


def _compute_part_center_transformed(
    part: MeshPart,
    global_center: Tuple[float, float, float],
    scale: float,
    rotate_z_deg: float,
) -> Tuple[float, float, float]:
    return _transform_vert(part.center, global_center, scale, rotate_z_deg)


def generate_yft_xml_blueprint(
    model: ParsedModel,
    spawn_name: str,
    stream_dir: Path,
    part_overrides: Dict[str, str],
    scale_factor: float = 1.0,
    rotate_z_deg: float = 0.0,
    texture_names: List[str] | None = None,
) -> str:
    """Write <spawn_name>.yft.xml with GTA V Fragment skeleton, bones, and physics bounds."""
    stream_dir.mkdir(parents=True, exist_ok=True)
    texture_names = texture_names or [f"{spawn_name}_body_diff"]

    if model.parts:
        bx0, by0, bz0 = model.bbox_min
        bx1, by1, bz1 = model.bbox_max
        global_center = ((bx0 + bx1) * 0.5, (by0 + by1) * 0.5, bz0)
        sx = (bx1 - bx0) * scale_factor
        sy = (by1 - by0) * scale_factor
        sz = (bz1 - bz0) * scale_factor
        if abs(abs(rotate_z_deg) - 90.0) < 1e-3 or abs(abs(rotate_z_deg) - 270.0) < 1e-3:
            sx, sy = sy, sx
    else:
        global_center = (0.0, 0.0, 0.0)
        sx, sy, sz = 1.95, 4.55, 1.38

    bmin = (-sx * 0.5, -sy * 0.5, 0.0)
    bmax = (sx * 0.5, sy * 0.5, sz)
    bsphere_r = math.sqrt((sx * 0.5) ** 2 + (sy * 0.5) ** 2 + (sz * 0.5) ** 2)

    # Collect unique GTA bones & compute centroids
    bone_positions: Dict[str, Tuple[float, float, float]] = {
        "chassis": (0.0, 0.0, sz * 0.35),
    }
    bone_triangles: Dict[str, int] = {"chassis": 0}

    for part in model.parts:
        gid = part_overrides.get(part.name, part.gta_part)
        if gid == "ignore":
            continue
        pos = _compute_part_center_transformed(part, global_center, scale_factor, rotate_z_deg)
        bone_positions[gid] = pos
        bone_triangles[gid] = bone_triangles.get(gid, 0) + len(part.faces)

    # Ensure standard wheel dummies exist even if model lacked separate wheel objects
    wheel_defaults = {
        "wheel_lf": (-sx * 0.43, sy * 0.31, 0.33),
        "wheel_rf": (sx * 0.43, sy * 0.31, 0.33),
        "wheel_lr": (-sx * 0.43, -sy * 0.31, 0.33),
        "wheel_rr": (sx * 0.43, -sy * 0.31, 0.33),
    }
    for wk, wp in wheel_defaults.items():
        bone_positions.setdefault(wk, wp)

    root = ET.Element("Fragment")
    ET.SubElement(root, "Name").text = spawn_name
    ET.SubElement(root, "BoundingSphereCenter", x="0", y="0", z=f"{sz * 0.5:.4f}")
    ET.SubElement(root, "BoundingSphereRadius", value=f"{bsphere_r:.4f}")
    ET.SubElement(root, "UnknownB0", value="0")
    ET.SubElement(root, "UnknownB8", value="0")
    ET.SubElement(root, "UnknownBC", value="0")
    ET.SubElement(root, "UnknownC0", value="0")
    ET.SubElement(root, "UnknownC4", value="0")
    ET.SubElement(root, "UnknownCC", value="0")
    ET.SubElement(root, "GravityFactor", value="1")
    ET.SubElement(root, "BuoyancyFactor", value="1")

    drawable = ET.SubElement(root, "Drawable")
    ET.SubElement(drawable, "Name").text = f"{spawn_name}_skel"
    ET.SubElement(drawable, "BoundingSphereCenter", x="0", y="0", z=f"{sz * 0.5:.4f}")
    ET.SubElement(drawable, "BoundingSphereRadius", value=f"{bsphere_r:.4f}")
    ET.SubElement(drawable, "BoundingBoxMin", x=f"{bmin[0]:.4f}", y=f"{bmin[1]:.4f}", z=f"{bmin[2]:.4f}")
    ET.SubElement(drawable, "BoundingBoxMax", x=f"{bmax[0]:.4f}", y=f"{bmax[1]:.4f}", z=f"{bmax[2]:.4f}")
    ET.SubElement(drawable, "LodDistHigh", value="15")
    ET.SubElement(drawable, "LodDistMed", value="35")
    ET.SubElement(drawable, "LodDistLow", value="75")
    ET.SubElement(drawable, "LodDistVlow", value="150")

    # ShaderGroup
    sg = ET.SubElement(drawable, "ShaderGroup")
    ET.SubElement(sg, "TextureDictionary")
    shaders = ET.SubElement(sg, "Shaders")
    for tname in texture_names[:16]:
        sh = ET.SubElement(shaders, "Item")
        ET.SubElement(sh, "Name").text = "vehicle_paint1" if "body" in tname else "vehicle_mesh"
        ET.SubElement(sh, "FileName").text = "vehicle_paint1.sps" if "body" in tname else "vehicle_mesh.sps"
        ET.SubElement(sh, "RenderBucket", value="0")
        params = ET.SubElement(sh, "Parameters")
        p_el = ET.SubElement(params, "Item", name="DiffuseSampler", type="Texture")
        ET.SubElement(p_el, "Name").text = tname

    # Skeleton
    skel = ET.SubElement(drawable, "Skeleton")
    ET.SubElement(skel, "Unknown1C", value="0")
    ET.SubElement(skel, "Unknown50", value="0")
    ET.SubElement(skel, "Unknown54", value="0")
    ET.SubElement(skel, "Unknown58", value="0")
    bones_el = ET.SubElement(skel, "Bones")

    bone_order = ["chassis"] + [b for b in sorted(bone_positions.keys()) if b != "chassis"]
    for idx, bname in enumerate(bone_order):
        bx, by, bz = bone_positions[bname]
        b_el = ET.SubElement(bones_el, "Item")
        ET.SubElement(b_el, "Name").text = bname
        ET.SubElement(b_el, "Tag", value=str(idx))
        ET.SubElement(b_el, "Index", value=str(idx))
        ET.SubElement(b_el, "ParentIndex", value="-1" if idx == 0 else "0")
        ET.SubElement(b_el, "SiblingIndex", value="-1" if idx == 0 or idx == len(bone_order) - 1 else str(idx + 1))
        ET.SubElement(b_el, "Flags").text = "RotX, RotY, RotZ, TransX, TransY, TransZ"
        ET.SubElement(b_el, "Translation", x=f"{bx:.4f}", y=f"{by:.4f}", z=f"{bz:.4f}")
        ET.SubElement(b_el, "Rotation", x="0", y="0", z="0", w="1")
        ET.SubElement(b_el, "Scale", x="1", y="1", z="1")

    # Physics / Bounds
    physics = ET.SubElement(root, "Physics")
    lod1 = ET.SubElement(physics, "LOD1")
    ET.SubElement(lod1, "Mass", value="1480")
    ET.SubElement(lod1, "MaxAngVelocity", value="6")
    bounds = ET.SubElement(lod1, "Bounds")
    ET.SubElement(bounds, "Type").text = "Composite"
    ET.SubElement(bounds, "BoxCenter", x="0", y="0", z=f"{sz * 0.5:.4f}")
    ET.SubElement(bounds, "BoxMin", x=f"{bmin[0]:.4f}", y=f"{bmin[1]:.4f}", z=f"{bmin[2]:.4f}")
    ET.SubElement(bounds, "BoxMax", x=f"{bmax[0]:.4f}", y=f"{bmax[1]:.4f}", z=f"{bmax[2]:.4f}")
    children = ET.SubElement(bounds, "Children")
    chassis_col = ET.SubElement(children, "Item")
    ET.SubElement(chassis_col, "Type").text = "Box"
    ET.SubElement(chassis_col, "MaterialIndex", value="110")  # Car metal
    ET.SubElement(chassis_col, "BoxMin", x=f"{bmin[0]:.4f}", y=f"{bmin[1]:.4f}", z=f"{0.25:.4f}")
    ET.SubElement(chassis_col, "BoxMax", x=f"{bmax[0]:.4f}", y=f"{bmax[1]:.4f}", z=f"{bmax[2]:.4f}")

    # Vehicle Glass Windows & Lights summary comment for Sollumz/CodeWalker users
    ET.SubElement(root, "VehicleGlassWindows")
    note = ET.SubElement(root, "FiveMCarStudioMeta")
    ET.SubElement(note, "SourceFile").text = model.file_name
    ET.SubElement(note, "TotalTriangles", value=str(model.total_triangles))
    ET.SubElement(note, "BoneCount", value=str(len(bone_order)))
    ET.SubElement(note, "ScaleApplied", value=f"{scale_factor:.4f}")
    ET.SubElement(note, "RotateZDegrees", value=f"{rotate_z_deg:.2f}")

    _indent_xml(root)
    out_path = stream_dir / f"{spawn_name}.yft.xml"
    ET.ElementTree(root).write(out_path, encoding="utf-8", xml_declaration=True)
    return str(out_path)
