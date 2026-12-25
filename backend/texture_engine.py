"""Texture processing engine: extracts, resizes (power-of-2), writes valid DDS files
(with optional texconv.exe BC1/BC3 compression), and generates CodeWalker .ytd.xml.
"""

from __future__ import annotations

import io
import math
import re
import struct
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image, ImageDraw

from .mesh_parser import ParsedModel, TextureAsset


def _safe_tex_name(name: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip().lower()).strip("_")
    return clean[:32] or "texture"


def _nearest_pow2(val: int, max_size: int) -> int:
    val = max(4, min(val, max_size))
    p = 1
    while p * 2 <= val:
        p *= 2
    return max(4, min(p, max_size))


def _has_transparency(img: Image.Image) -> bool:
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        alpha = rgba.getchannel("A")
        extrema = alpha.getextrema()
        return extrema[0] < 250
    return False


def _write_uncompressed_dds(img: Image.Image, out_path: Path, mipmaps: bool = True) -> int:
    """Write a standards-compliant 32-bit BGRA DDS file with optional mipmap chain.
    Opens cleanly in DirectX, OpenIV, CodeWalker, GIMP, and Blender.
    """
    rgba = img.convert("RGBA")
    w, h = rgba.size

    levels: List[Image.Image] = [rgba]
    if mipmaps:
        cw, ch = w, h
        while cw > 1 or ch > 1:
            cw = max(1, cw // 2)
            ch = max(1, ch // 2)
            levels.append(levels[-1].resize((cw, ch), Image.Resampling.LANCZOS))

    # DDS header constants
    DDSD_CAPS = 0x1
    DDSD_HEIGHT = 0x2
    DDSD_WIDTH = 0x4
    DDSD_PITCH = 0x8
    DDSD_PIXELFORMAT = 0x1000
    DDSD_MIPMAPCOUNT = 0x20000
    DDPF_ALPHAPIXELS = 0x1
    DDPF_RGB = 0x40
    DDSCAPS_TEXTURE = 0x1000
    DDSCAPS_COMPLEX = 0x8
    DDSCAPS_MIPMAP = 0x400000

    flags = DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PITCH | DDSD_PIXELFORMAT
    caps = DDSCAPS_TEXTURE
    if len(levels) > 1:
        flags |= DDSD_MIPMAPCOUNT
        caps |= DDSCAPS_COMPLEX | DDSCAPS_MIPMAP

    pitch = w * 4
    header = struct.pack(
        "<4sIIIIIII44sIIIIIIIIIIIII",
        b"DDS ",
        124,            # dwSize
        flags,
        h,
        w,
        pitch,
        0,              # dwDepth
        len(levels),    # dwMipMapCount
        b"\x00" * 44,   # dwReserved1
        32,             # ddspf.dwSize
        DDPF_RGB | DDPF_ALPHAPIXELS,
        0,              # ddspf.dwFourCC
        32,             # dwRGBBitCount
        0x00FF0000,     # R mask (BGRA in little endian)
        0x0000FF00,     # G mask
        0x000000FF,     # B mask
        0xFF000000,     # A mask
        caps,
        0, 0, 0, 0,     # dwCaps2, dwCaps3, dwCaps4, dwReserved2
    )
    assert len(header) == 128, f"Expected 128-byte DDS header, got {len(header)}"

    with out_path.open("wb") as f:
        f.write(header)
        for lvl in levels:
            # Convert RGBA bytes to BGRA
            raw = lvl.tobytes("raw", "BGRA")
            f.write(raw)
    return len(levels)


def _create_fallback_texture(name: str, rgb: tuple[float, float, float], size: int = 256, alpha: int = 255) -> Image.Image:
    r = max(0, min(255, int(rgb[0] * 255)))
    g = max(0, min(255, int(rgb[1] * 255)))
    b = max(0, min(255, int(rgb[2] * 255)))
    img = Image.new("RGBA", (size, size), (r, g, b, alpha))
    draw = ImageDraw.Draw(img)
    # Subtle micro-shading so material looks refined instead of dead flat
    step = max(8, size // 16)
    for y in range(0, size, step):
        shade = int((y / max(size, 1) - 0.5) * 14)
        cr = max(0, min(255, r + shade))
        cg = max(0, min(255, g + shade))
        cb = max(0, min(255, b + shade))
        draw.rectangle([0, y, size, y + step], fill=(cr, cg, cb, alpha))
    return img


def _convert_with_texconv(src_png: Path, out_dir: Path, texconv_path: str, fmt: str) -> Optional[Path]:
    exe = Path(texconv_path)
    if not exe.exists():
        return None
    try:
        cmd = [str(exe), "-f", fmt, "-m", "0", "-y", "-o", str(out_dir), str(src_png)]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        expected = out_dir / (src_png.stem + ".dds")
        if res.returncode == 0 and expected.exists():
            return expected
    except Exception:
        pass
    return None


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


def process_textures_and_ytd(
    model: ParsedModel,
    spawn_name: str,
    stream_dir: Path,
    max_tex_size: int = 1024,
    texconv_path: str = "",
) -> Dict[str, Any]:
    """Export all textures as power-of-2 .dds into stream/<spawn_name>/ and write <spawn_name>.ytd.xml."""
    tex_dir = stream_dir / spawn_name
    tex_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = tex_dir / "_src_png"

    exported: List[Dict[str, Any]] = []
    used_names: set[str] = set()

    def unique_name(raw: str) -> str:
        base = _safe_tex_name(raw)
        name = base
        idx = 1
        while name in used_names:
            name = f"{base[:28]}_{idx}"
            idx += 1
        used_names.add(name)
        return name

    # 1) Process real textures from model
    for tex in model.textures:
        img: Optional[Image.Image] = None
        try:
            if tex.embedded_bytes:
                img = Image.open(io.BytesIO(tex.embedded_bytes))
            elif tex.source_path and Path(tex.source_path).exists():
                img = Image.open(tex.source_path)
        except Exception:
            img = None
        if img is None:
            continue

        tname = unique_name(tex.name)
        w = _nearest_pow2(img.width, max_tex_size)
        h = _nearest_pow2(img.height, max_tex_size)
        if (w, h) != img.size:
            img = img.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
        else:
            img = img.convert("RGBA")

        has_alpha = _has_transparency(img)
        cw_format = "D3DFMT_DXT5" if has_alpha else "D3DFMT_DXT1"
        dds_path = tex_dir / f"{tname}.dds"
        used_texconv = False

        if texconv_path:
            tmp_dir.mkdir(exist_ok=True)
            tmp_png = tmp_dir / f"{tname}.png"
            img.save(tmp_png, "PNG")
            bc_fmt = "BC3_UNORM" if has_alpha else "BC1_UNORM"
            converted = _convert_with_texconv(tmp_png, tex_dir, texconv_path, bc_fmt)
            if converted is not None:
                used_texconv = True
                mips = int(math.floor(math.log2(max(w, h)))) + 1

        if not used_texconv:
            cw_format = "D3DFMT_A8R8G8B8"
            mips = _write_uncompressed_dds(img, dds_path, mipmaps=True)

        exported.append({
            "name": tname,
            "filename": f"{tname}.dds",
            "width": w,
            "height": h,
            "mipmaps": mips,
            "format": cw_format,
            "size_bytes": dds_path.stat().st_size if dds_path.exists() else 0,
            "has_alpha": has_alpha,
            "source": "model",
        })

    # Clean up temporary PNGs if created
    if tmp_dir.exists():
        for f in tmp_dir.glob("*"):
            f.unlink(missing_ok=True)
        tmp_dir.rmdir()

    # 2) If model had no bitmap textures, generate crisp material textures so YTD is never empty
    if not exported:
        seen_mats: set[str] = set()
        for part in model.parts:
            mat_label = part.material_name or part.gta_part
            if mat_label in seen_mats:
                continue
            seen_mats.add(mat_label)
            tname = unique_name(f"{spawn_name}_{mat_label}")
            is_glass = "glass" in part.gta_part or "window" in part.gta_part or "windscreen" in part.gta_part
            alpha = 110 if is_glass else 255
            img = _create_fallback_texture(tname, part.color_rgb, size=min(256, max_tex_size), alpha=alpha)
            dds_path = tex_dir / f"{tname}.dds"
            mips = _write_uncompressed_dds(img, dds_path, mipmaps=True)
            exported.append({
                "name": tname,
                "filename": f"{tname}.dds",
                "width": img.width,
                "height": img.height,
                "mipmaps": mips,
                "format": "D3DFMT_A8R8G8B8",
                "size_bytes": dds_path.stat().st_size,
                "has_alpha": is_glass,
                "source": "generated_material",
            })

    # Ensure at least one default diffuse texture even for bare .blend/.fbx probe
    if not exported:
        tname = unique_name(f"{spawn_name}_body_diff")
        img = _create_fallback_texture(tname, (0.78, 0.22, 0.16), size=256)
        dds_path = tex_dir / f"{tname}.dds"
        mips = _write_uncompressed_dds(img, dds_path, mipmaps=True)
        exported.append({
            "name": tname,
            "filename": f"{tname}.dds",
            "width": 256,
            "height": 256,
            "mipmaps": mips,
            "format": "D3DFMT_A8R8G8B8",
            "size_bytes": dds_path.stat().st_size,
            "has_alpha": False,
            "source": "placeholder",
        })

    # 3) Write CodeWalker-compatible <spawn_name>.ytd.xml
    root = ET.Element("TextureDictionary")
    for item in exported:
        el = ET.SubElement(root, "Item")
        ET.SubElement(el, "Name").text = item["name"]
        ET.SubElement(el, "Unk32", value="0")
        ET.SubElement(el, "Usage").text = "DIFFUSE"
        ET.SubElement(el, "UsageFlags").text = "NOT_HALF, HD_SPLIT"
        ET.SubElement(el, "ExtraFlags", value="0")
        ET.SubElement(el, "Width", value=str(item["width"]))
        ET.SubElement(el, "Height", value=str(item["height"]))
        ET.SubElement(el, "MipLevels", value=str(item["mipmaps"]))
        ET.SubElement(el, "Format").text = item["format"]
        ET.SubElement(el, "FileName").text = item["filename"]

    _indent_xml(root)
    ytd_xml_path = stream_dir / f"{spawn_name}.ytd.xml"
    tree = ET.ElementTree(root)
    tree.write(ytd_xml_path, encoding="utf-8", xml_declaration=True)

    total_bytes = sum(x["size_bytes"] for x in exported)
    return {
        "ytd_xml": str(ytd_xml_path),
        "textures_dir": str(tex_dir),
        "count": len(exported),
        "total_mb": round(total_bytes / (1024 * 1024), 2),
        "items": exported,
    }
