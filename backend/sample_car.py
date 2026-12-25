"""Generates a clean sample 3D sports car (.obj + .mtl + diffuse texture)
so users can test the full FiveM Car Studio pipeline in one click.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw

from .config import SAMPLES_DIR


def _box_mesh(
    cx: float, cy: float, cz: float,
    sx: float, sy: float, sz: float,
) -> Tuple[List[Tuple[float, float, float]], List[Tuple[int, int, int, int]]]:
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    verts = [
        (cx - hx, cy - hy, cz - hz),
        (cx + hx, cy - hy, cz - hz),
        (cx + hx, cy + hy, cz - hz),
        (cx - hx, cy + hy, cz - hz),
        (cx - hx, cy - hy, cz + hz),
        (cx + hx, cy - hy, cz + hz),
        (cx + hx, cy + hy, cz + hz),
        (cx - hx, cy + hy, cz + hz),
    ]
    quads = [
        (0, 3, 2, 1),  # bottom
        (4, 5, 6, 7),  # top
        (0, 1, 5, 4),  # rear
        (2, 3, 7, 6),  # front
        (0, 4, 7, 3),  # left
        (1, 2, 6, 5),  # right
    ]
    return verts, quads


def _cylinder_x(
    cx: float, cy: float, cz: float,
    radius: float, width: float, segs: int = 16,
) -> Tuple[List[Tuple[float, float, float]], List[Tuple[int, int, int]]]:
    hw = width * 0.5
    verts: List[Tuple[float, float, float]] = []
    faces: List[Tuple[int, int, int]] = []
    for i in range(segs):
        ang = (2.0 * math.pi * i) / segs
        y = cy + math.cos(ang) * radius
        z = cz + math.sin(ang) * radius
        verts.append((cx - hw, y, z))
        verts.append((cx + hw, y, z))
    left_center = len(verts)
    verts.append((cx - hw, cy, cz))
    right_center = len(verts)
    verts.append((cx + hw, cy, cz))
    for i in range(segs):
        ni = (i + 1) % segs
        l0, r0 = i * 2, i * 2 + 1
        l1, r1 = ni * 2, ni * 2 + 1
        faces.append((l0, l1, r1))
        faces.append((l0, r1, r0))
        faces.append((left_center, l1, l0))
        faces.append((right_center, r0, r1))
    return verts, faces


def ensure_sample_car() -> Path:
    """Create samples/gt_apex_sample.obj (+ .mtl + paint texture) if missing and return its path."""
    obj_path = SAMPLES_DIR / "gt_apex_sample.obj"
    mtl_path = SAMPLES_DIR / "gt_apex_sample.mtl"
    tex_path = SAMPLES_DIR / "gt_apex_paint.png"

    if not tex_path.exists():
        img = Image.new("RGB", (512, 512), (185, 36, 32))
        draw = ImageDraw.Draw(img)
        # Subtle racing stripe
        draw.rectangle([232, 0, 280, 512], fill=(242, 244, 248))
        draw.rectangle([222, 0, 228, 512], fill=(20, 20, 24))
        draw.rectangle([284, 0, 290, 512], fill=(20, 20, 24))
        img.save(tex_path, "PNG")

    if not mtl_path.exists():
        mtl_path.write_text(
            """# FiveM Car Studio Sample Car Materials
newmtl car_paint
Kd 0.80 0.16 0.14
map_Kd gt_apex_paint.png

newmtl glass_tint
Kd 0.18 0.28 0.38
d 0.45

newmtl tire_rubber
Kd 0.11 0.11 0.13

newmtl rim_alloy
Kd 0.72 0.75 0.80

newmtl light_front
Kd 0.98 0.95 0.78

newmtl light_rear
Kd 0.90 0.10 0.10

newmtl carbon_trim
Kd 0.14 0.15 0.18

newmtl interior_dark
Kd 0.22 0.22 0.25
""",
            encoding="utf-8",
        )

    if obj_path.exists():
        return obj_path

    lines: List[str] = [
        "# FiveM Car Studio — Sample GT Apex Sports Car",
        "mtllib gt_apex_sample.mtl",
    ]
    v_offset = 1

    def write_box(name: str, mat: str, cx: float, cy: float, cz: float, sx: float, sy: float, sz: float) -> None:
        nonlocal v_offset
        verts, quads = _box_mesh(cx, cy, cz, sx, sy, sz)
        lines.append(f"o {name}")
        lines.append(f"usemtl {mat}")
        for x, y, z in verts:
            lines.append(f"v {x:.4f} {y:.4f} {z:.4f}")
        for a, b, c, d in quads:
            lines.append(f"f {a + v_offset} {b + v_offset} {c + v_offset} {d + v_offset}")
        v_offset += len(verts)

    def write_wheel(name: str, cx: float, cy: float, cz: float) -> None:
        nonlocal v_offset
        verts, faces = _cylinder_x(cx, cy, cz, 0.34, 0.24, segs=18)
        lines.append(f"o {name}")
        lines.append("usemtl tire_rubber")
        for x, y, z in verts:
            lines.append(f"v {x:.4f} {y:.4f} {z:.4f}")
        for a, b, c in faces:
            lines.append(f"f {a + v_offset} {b + v_offset} {c + v_offset}")
        v_offset += len(verts)

    # Main chassis & body panels (GTA V coordinates: +Y forward, +Z up)
    write_box("chassis", "car_paint", 0.0, 0.0, 0.56, 1.88, 4.30, 0.44)
    write_box("bodyshell_cabin", "car_paint", 0.0, -0.22, 1.08, 1.56, 2.02, 0.44)
    write_box("bonnet", "car_paint", 0.0, 1.38, 0.80, 1.72, 1.30, 0.14)
    write_box("boot", "car_paint", 0.0, -1.62, 0.82, 1.70, 0.86, 0.16)
    write_box("bumper_f", "carbon_trim", 0.0, 2.18, 0.40, 1.92, 0.28, 0.34)
    write_box("bumper_r", "carbon_trim", 0.0, -2.18, 0.42, 1.92, 0.28, 0.36)
    write_box("spoiler", "carbon_trim", 0.0, -2.02, 1.06, 1.66, 0.28, 0.07)

    # Doors
    write_box("door_dside_f", "car_paint", -0.94, 0.05, 0.62, 0.08, 1.28, 0.54)
    write_box("door_pside_f", "car_paint", 0.94, 0.05, 0.62, 0.08, 1.28, 0.54)

    # Glass
    write_box("windscreen", "glass_tint", 0.0, 0.78, 1.06, 1.44, 0.12, 0.42)
    write_box("windscreen_r", "glass_tint", 0.0, -1.24, 1.06, 1.38, 0.12, 0.38)
    write_box("window_lf", "glass_tint", -0.80, -0.10, 1.05, 0.06, 1.15, 0.36)
    write_box("window_rf", "glass_tint", 0.80, -0.10, 1.05, 0.06, 1.15, 0.36)

    # Lights
    write_box("headlight_l", "light_front", -0.66, 2.16, 0.64, 0.38, 0.14, 0.14)
    write_box("headlight_r", "light_front", 0.66, 2.16, 0.64, 0.38, 0.14, 0.14)
    write_box("taillight_l", "light_rear", -0.66, -2.18, 0.66, 0.42, 0.12, 0.12)
    write_box("taillight_r", "light_rear", 0.66, -2.18, 0.66, 0.42, 0.12, 0.12)

    # Interior & Exhaust
    write_box("interior", "interior_dark", 0.0, -0.15, 0.78, 1.32, 1.45, 0.36)
    write_box("exhaust", "rim_alloy", 0.48, -2.28, 0.28, 0.18, 0.20, 0.10)

    # 4 Wheels
    write_wheel("wheel_lf", -0.86, 1.36, 0.34)
    write_wheel("wheel_rf", 0.86, 1.36, 0.34)
    write_wheel("wheel_lr", -0.86, -1.36, 0.34)
    write_wheel("wheel_rr", 0.86, -1.36, 0.34)

    obj_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return obj_path
