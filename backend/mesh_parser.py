"""Pure-Python 3D model parser (.obj, .glb, .gltf, .stl, .dae, .blend/.fbx probe)
and smart GTA V / FiveM vehicle part classifier.
"""

from __future__ import annotations

import base64
import json
import math
import re
import struct
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .config import PART_COLOR_MAP


@dataclass
class MeshPart:
    name: str
    vertices: List[Tuple[float, float, float]] = field(default_factory=list)
    faces: List[Tuple[int, int, int]] = field(default_factory=list)
    normals: List[Tuple[float, float, float]] = field(default_factory=list)
    uvs: List[Tuple[float, float]] = field(default_factory=list)
    material_name: str = ""
    color_rgb: Tuple[float, float, float] = (0.78, 0.80, 0.84)
    gta_part: str = "chassis"
    confidence: float = 0.5
    detection_reason: str = "default"
    bbox_min: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    bbox_max: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    center: Tuple[float, float, float] = (0.0, 0.0, 0.0)

    def compute_bounds(self) -> None:
        if not self.vertices:
            self.bbox_min = (0.0, 0.0, 0.0)
            self.bbox_max = (0.0, 0.0, 0.0)
            self.center = (0.0, 0.0, 0.0)
            return
        xs = [v[0] for v in self.vertices]
        ys = [v[1] for v in self.vertices]
        zs = [v[2] for v in self.vertices]
        self.bbox_min = (min(xs), min(ys), min(zs))
        self.bbox_max = (max(xs), max(ys), max(zs))
        self.center = (
            (self.bbox_min[0] + self.bbox_max[0]) * 0.5,
            (self.bbox_min[1] + self.bbox_max[1]) * 0.5,
            (self.bbox_min[2] + self.bbox_max[2]) * 0.5,
        )


@dataclass
class TextureAsset:
    name: str
    source_path: Optional[str] = None
    embedded_bytes: Optional[bytes] = None
    mime_type: str = "image/png"
    role: str = "diffuse"


@dataclass
class ParsedModel:
    file_path: str
    file_name: str
    extension: str
    parts: List[MeshPart] = field(default_factory=list)
    textures: List[TextureAsset] = field(default_factory=list)
    total_vertices: int = 0
    total_triangles: int = 0
    bbox_min: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    bbox_max: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    dimensions: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    suggested_scale: float = 1.0
    detected_up_axis: str = "Z"
    detected_forward_axis: str = "+Y"
    requires_blender: bool = False
    warnings: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)


def _normalize_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def _parse_mtl(mtl_path: Path) -> Tuple[Dict[str, Tuple[float, float, float]], List[TextureAsset]]:
    materials: Dict[str, Tuple[float, float, float]] = {}
    textures: List[TextureAsset] = []
    seen_tex: set[str] = set()
    if not mtl_path.exists():
        return materials, textures
    current_mat = ""
    try:
        for raw in mtl_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            tokens = line.split()
            key = tokens[0].lower()
            if key == "newmtl" and len(tokens) > 1:
                current_mat = " ".join(tokens[1:])
                materials.setdefault(current_mat, (0.76, 0.78, 0.82))
            elif key == "kd" and current_mat and len(tokens) >= 4:
                try:
                    materials[current_mat] = (
                        max(0.0, min(1.0, float(tokens[1]))),
                        max(0.0, min(1.0, float(tokens[2]))),
                        max(0.0, min(1.0, float(tokens[3]))),
                    )
                except ValueError:
                    pass
            elif key in ("map_kd", "map_ks", "map_bump", "bump", "norm", "map_d") and len(tokens) >= 2:
                tex_ref = " ".join(tokens[1:]).strip('"')
                tex_path = (mtl_path.parent / tex_ref)
                if not tex_path.exists():
                    tex_path = mtl_path.parent / Path(tex_ref).name
                if tex_path.exists():
                    key_str = str(tex_path.resolve())
                    if key_str not in seen_tex:
                        seen_tex.add(key_str)
                        role = "diffuse"
                        if key in ("map_bump", "bump", "norm"):
                            role = "normal"
                        elif key == "map_ks":
                            role = "specular"
                        elif key == "map_d":
                            role = "alpha"
                        textures.append(
                            TextureAsset(
                                name=tex_path.stem,
                                source_path=str(tex_path),
                                role=role,
                            )
                        )
    except Exception:
        pass
    return materials, textures


def _parse_obj(file_path: Path) -> ParsedModel:
    model = ParsedModel(
        file_path=str(file_path),
        file_name=file_path.name,
        extension=file_path.suffix.lower(),
    )
    global_verts: List[Tuple[float, float, float]] = []
    global_uvs: List[Tuple[float, float]] = []
    global_norms: List[Tuple[float, float, float]] = []
    materials: Dict[str, Tuple[float, float, float]] = {}

    parts_map: Dict[str, MeshPart] = {}
    vert_remap: Dict[str, Dict[int, int]] = {}
    current_obj = "body"
    current_mat = ""

    def get_part(name: str) -> MeshPart:
        if name not in parts_map:
            p = MeshPart(name=name, material_name=current_mat)
            if current_mat in materials:
                p.color_rgb = materials[current_mat]
            parts_map[name] = p
            vert_remap[name] = {}
        return parts_map[name]

    with file_path.open("r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            tokens = line.split()
            tag = tokens[0]
            if tag == "mtllib" and len(tokens) >= 2:
                mtl_name = " ".join(tokens[1:])
                mtl_path = file_path.parent / mtl_name
                mats, texs = _parse_mtl(mtl_path)
                materials.update(mats)
                model.textures.extend(texs)
            elif tag == "v" and len(tokens) >= 4:
                try:
                    global_verts.append((float(tokens[1]), float(tokens[2]), float(tokens[3])))
                except ValueError:
                    pass
            elif tag == "vt" and len(tokens) >= 3:
                try:
                    global_uvs.append((float(tokens[1]), float(tokens[2])))
                except ValueError:
                    pass
            elif tag == "vn" and len(tokens) >= 4:
                try:
                    global_norms.append((float(tokens[1]), float(tokens[2]), float(tokens[3])))
                except ValueError:
                    pass
            elif tag in ("o", "g") and len(tokens) >= 2:
                obj_name = " ".join(tokens[1:])
                if obj_name:
                    current_obj = obj_name
            elif tag == "usemtl" and len(tokens) >= 2:
                current_mat = " ".join(tokens[1:])
                p = get_part(current_obj)
                if not p.material_name:
                    p.material_name = current_mat
                    if current_mat in materials:
                        p.color_rgb = materials[current_mat]
            elif tag == "f" and len(tokens) >= 4:
                p = get_part(current_obj)
                remap = vert_remap[current_obj]
                face_indices: List[int] = []
                for corner in tokens[1:]:
                    c_parts = corner.split("/")
                    try:
                        vi = int(c_parts[0])
                        if vi < 0:
                            vi = len(global_verts) + vi
                        else:
                            vi -= 1
                    except ValueError:
                        continue
                    if not (0 <= vi < len(global_verts)):
                        continue
                    if vi not in remap:
                        remap[vi] = len(p.vertices)
                        p.vertices.append(global_verts[vi])
                        if len(c_parts) > 1 and c_parts[1]:
                            try:
                                ti = int(c_parts[1])
                                ti = len(global_uvs) + ti if ti < 0 else ti - 1
                                if 0 <= ti < len(global_uvs):
                                    p.uvs.append(global_uvs[ti])
                            except ValueError:
                                pass
                    face_indices.append(remap[vi])
                # Fan triangulate polygon faces
                for i in range(1, len(face_indices) - 1):
                    p.faces.append((face_indices[0], face_indices[i], face_indices[i + 1]))

    # Keep only non-empty parts
    model.parts = [p for p in parts_map.values() if p.vertices and p.faces]
    # Also scan folder for sidecar textures if none found in MTL
    if not model.textures:
        for ext in ("*.png", "*.jpg", "*.jpeg", "*.tga", "*.dds", "*.bmp"):
            for img_path in sorted(file_path.parent.glob(ext))[:12]:
                model.textures.append(TextureAsset(name=img_path.stem, source_path=str(img_path)))
    return model


def _read_accessor_floats(gltf: Dict[str, Any], bin_data: bytes, accessor_idx: int) -> Tuple[List[Tuple[float, ...]], int]:
    acc = gltf["accessors"][accessor_idx]
    bv = gltf["bufferViews"][acc["bufferView"]]
    count = acc["count"]
    comp_type = acc["componentType"]
    acc_type = acc["type"]
    num_comps = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}.get(acc_type, 1)
    fmt_char = {5126: "f", 5123: "H", 5125: "I", 5121: "B", 5122: "h", 5120: "b"}.get(comp_type, "f")
    comp_size = struct.calcsize(fmt_char)
    byte_offset = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride") or (comp_size * num_comps)
    out: List[Tuple[float, ...]] = []
    unpacker = struct.Struct("<" + fmt_char * num_comps)
    for i in range(count):
        off = byte_offset + i * stride
        if off + unpacker.size <= len(bin_data):
            out.append(unpacker.unpack_from(bin_data, off))
    return out, num_comps


def _mat4_mul(a: List[float], b: List[float]) -> List[float]:
    res = [0.0] * 16
    for col in range(4):
        for row in range(4):
            res[col * 4 + row] = sum(a[k * 4 + row] * b[col * 4 + k] for k in range(4))
    return res


def _node_matrix(node: Dict[str, Any]) -> List[float]:
    if "matrix" in node:
        return list(node["matrix"])
    tx, ty, tz = node.get("translation", [0.0, 0.0, 0.0])
    qx, qy, qz, qw = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
    sx, sy, sz = node.get("scale", [1.0, 1.0, 1.0])
    xx, yy, zz = qx * qx, qy * qy, qz * qz
    xy, xz, yz = qx * qy, qx * qz, qy * qz
    wx, wy, wz = qw * qx, qw * qy, qw * qz
    return [
        (1 - 2 * (yy + zz)) * sx, (2 * (xy + wz)) * sx, (2 * (xz - wy)) * sx, 0.0,
        (2 * (xy - wz)) * sy, (1 - 2 * (xx + zz)) * sy, (2 * (yz + wx)) * sy, 0.0,
        (2 * (xz + wy)) * sz, (2 * (yz - wx)) * sz, (1 - 2 * (xx + yy)) * sz, 0.0,
        tx, ty, tz, 1.0,
    ]


def _transform_point(m: List[float], p: Tuple[float, float, float]) -> Tuple[float, float, float]:
    x, y, z = p
    return (
        m[0] * x + m[4] * y + m[8] * z + m[12],
        m[1] * x + m[5] * y + m[9] * z + m[13],
        m[2] * x + m[6] * y + m[10] * z + m[14],
    )


def _parse_gltf_or_glb(file_path: Path) -> ParsedModel:
    model = ParsedModel(
        file_path=str(file_path),
        file_name=file_path.name,
        extension=file_path.suffix.lower(),
    )
    raw = file_path.read_bytes()
    bin_chunks: List[bytes] = []
    if file_path.suffix.lower() == ".glb":
        magic, version, total_len = struct.unpack_from("<III", raw, 0)
        if magic != 0x46546C67:
            raise ValueError("Invalid GLB magic header")
        offset = 12
        gltf: Dict[str, Any] = {}
        while offset + 8 <= len(raw):
            chunk_len, chunk_type = struct.unpack_from("<II", raw, offset)
            offset += 8
            chunk_data = raw[offset : offset + chunk_len]
            offset += chunk_len
            if chunk_type == 0x4E4F534A:  # JSON
                gltf = json.loads(chunk_data.decode("utf-8"))
            elif chunk_type == 0x004E4942:  # BIN
                bin_chunks.append(chunk_data)
        bin_data = b"".join(bin_chunks)
    else:
        gltf = json.loads(raw.decode("utf-8"))
        buffers = gltf.get("buffers", [])
        if buffers:
            uri = buffers[0].get("uri", "")
            if uri.startswith("data:"):
                b64 = uri.split(",", 1)[1]
                bin_data = base64.b64decode(b64)
            elif uri:
                bin_data = (file_path.parent / uri).read_bytes()
            else:
                bin_data = b""
        else:
            bin_data = b""

    # Extract embedded/referenced textures
    images = gltf.get("images", [])
    for idx, img in enumerate(images):
        img_name = img.get("name") or f"texture_{idx}"
        mime = img.get("mimeType", "image/png")
        if "bufferView" in img:
            bv = gltf["bufferViews"][img["bufferView"]]
            start = bv.get("byteOffset", 0)
            end = start + bv["byteLength"]
            model.textures.append(
                TextureAsset(
                    name=_normalize_name(img_name) or f"texture_{idx}",
                    embedded_bytes=bin_data[start:end],
                    mime_type=mime,
                )
            )
        elif "uri" in img:
            uri = img["uri"]
            if uri.startswith("data:"):
                header, b64 = uri.split(",", 1)
                if "jpeg" in header or "jpg" in header:
                    mime = "image/jpeg"
                model.textures.append(
                    TextureAsset(
                        name=_normalize_name(img_name) or f"texture_{idx}",
                        embedded_bytes=base64.b64decode(b64),
                        mime_type=mime,
                    )
                )
            else:
                img_path = file_path.parent / uri
                if img_path.exists():
                    model.textures.append(
                        TextureAsset(
                            name=img_path.stem,
                            source_path=str(img_path),
                            mime_type=mime,
                        )
                    )

    materials_list = gltf.get("materials", [])
    meshes = gltf.get("meshes", [])
    nodes = gltf.get("nodes", [])
    identity = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]

    def visit_node(node_idx: int, parent_mat: List[float]) -> None:
        if not (0 <= node_idx < len(nodes)):
            return
        node = nodes[node_idx]
        world_mat = _mat4_mul(parent_mat, _node_matrix(node))
        if "mesh" in node:
            mesh = meshes[node["mesh"]]
            mesh_name = node.get("name") or mesh.get("name") or f"mesh_{node['mesh']}"
            for p_idx, prim in enumerate(mesh.get("primitives", [])):
                attrs = prim.get("attributes", {})
                if "POSITION" not in attrs:
                    continue
                verts_raw, _ = _read_accessor_floats(gltf, bin_data, attrs["POSITION"])
                # glTF is Y-up; convert to GTA V Z-up (x, -z, y)
                verts = []
                for vr in verts_raw:
                    wx, wy, wz = _transform_point(world_mat, (float(vr[0]), float(vr[1]), float(vr[2])))
                    verts.append((wx, -wz, wy))
                uvs: List[Tuple[float, float]] = []
                if "TEXCOORD_0" in attrs:
                    uvs_raw, _ = _read_accessor_floats(gltf, bin_data, attrs["TEXCOORD_0"])
                    uvs = [(float(u[0]), float(u[1])) for u in uvs_raw]
                faces: List[Tuple[int, int, int]] = []
                if "indices" in prim:
                    idx_raw, _ = _read_accessor_floats(gltf, bin_data, prim["indices"])
                    flat = [int(x[0]) for x in idx_raw]
                    for i in range(0, len(flat) - 2, 3):
                        faces.append((flat[i], flat[i + 1], flat[i + 2]))
                else:
                    for i in range(0, len(verts) - 2, 3):
                        faces.append((i, i + 1, i + 2))
                mat_name = ""
                color_rgb = (0.76, 0.78, 0.82)
                if "material" in prim and 0 <= prim["material"] < len(materials_list):
                    mat = materials_list[prim["material"]]
                    mat_name = mat.get("name", "")
                    pbr = mat.get("pbrMetallicRoughness", {})
                    bcf = pbr.get("baseColorFactor")
                    if bcf and len(bcf) >= 3:
                        color_rgb = (float(bcf[0]), float(bcf[1]), float(bcf[2]))
                part_name = mesh_name if len(mesh.get("primitives", [])) == 1 else f"{mesh_name}_{p_idx}"
                model.parts.append(
                    MeshPart(
                        name=part_name,
                        vertices=verts,
                        faces=faces,
                        uvs=uvs,
                        material_name=mat_name,
                        color_rgb=color_rgb,
                    )
                )
        for child_idx in node.get("children", []):
            visit_node(child_idx, world_mat)

    scenes = gltf.get("scenes", [])
    if scenes:
        active_scene = scenes[gltf.get("scene", 0)]
        for root_idx in active_scene.get("nodes", []):
            visit_node(root_idx, identity)
    else:
        for i in range(len(nodes)):
            visit_node(i, identity)

    model.notes.append("تم تحويل محور glTF (Y للأعلى) تلقائياً إلى محور GTA V (Z للأعلى).")
    return model


def _parse_stl(file_path: Path) -> ParsedModel:
    model = ParsedModel(
        file_path=str(file_path),
        file_name=file_path.name,
        extension=file_path.suffix.lower(),
    )
    raw = file_path.read_bytes()
    verts: List[Tuple[float, float, float]] = []
    faces: List[Tuple[int, int, int]] = []
    is_binary = False
    if len(raw) >= 84:
        tri_count = struct.unpack_from("<I", raw, 80)[0]
        if 84 + tri_count * 50 == len(raw):
            is_binary = True
            for i in range(tri_count):
                off = 84 + i * 50 + 12
                v1 = struct.unpack_from("<3f", raw, off)
                v2 = struct.unpack_from("<3f", raw, off + 12)
                v3 = struct.unpack_from("<3f", raw, off + 24)
                base = len(verts)
                verts.extend([v1, v2, v3])
                faces.append((base, base + 1, base + 2))
    if not is_binary:
        text = raw.decode("utf-8", errors="ignore")
        tri_verts: List[Tuple[float, float, float]] = []
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("vertex "):
                parts = s.split()
                if len(parts) >= 4:
                    tri_verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
                    if len(tri_verts) == 3:
                        base = len(verts)
                        verts.extend(tri_verts)
                        faces.append((base, base + 1, base + 2))
                        tri_verts = []
    if verts and faces:
        model.parts.append(MeshPart(name="chassis", vertices=verts, faces=faces))
    model.warnings.append("ملف STL لا يحتوي على خامات أو فصل للقطع — تم استيراده كقطعة هيكل واحدة.")
    return model


def _parse_dae(file_path: Path) -> ParsedModel:
    model = ParsedModel(
        file_path=str(file_path),
        file_name=file_path.name,
        extension=file_path.suffix.lower(),
    )
    tree = ET.parse(file_path)
    root = tree.getroot()
    ns = {"c": "http://www.collada.org/2005/11/COLLADASchema"}
    geoms = root.findall(".//c:library_geometries/c:geometry", ns)
    if not geoms:
        geoms = root.findall(".//geometry")
    for geom in geoms:
        name = geom.get("name") or geom.get("id") or "part"
        mesh_el = geom.find("c:mesh", ns) or geom.find("mesh")
        if mesh_el is None:
            continue
        sources: Dict[str, List[float]] = {}
        for src in (mesh_el.findall("c:source", ns) or mesh_el.findall("source")):
            sid = src.get("id", "")
            fa = src.find("c:float_array", ns) or src.find("float_array")
            if fa is not None and fa.text:
                sources[sid] = [float(x) for x in fa.text.split()]
        verts_el = mesh_el.find("c:vertices", ns) or mesh_el.find("vertices")
        pos_id = ""
        if verts_el is not None:
            for inp in (verts_el.findall("c:input", ns) or verts_el.findall("input")):
                if inp.get("semantic") == "POSITION":
                    pos_id = (inp.get("source") or "").lstrip("#")
        if pos_id not in sources:
            continue
        pos_arr = sources[pos_id]
        verts = [(pos_arr[i], pos_arr[i + 1], pos_arr[i + 2]) for i in range(0, len(pos_arr) - 2, 3)]
        faces: List[Tuple[int, int, int]] = []
        for prim_tag in ("triangles", "polylist"):
            for prim in (mesh_el.findall(f"c:{prim_tag}", ns) or mesh_el.findall(prim_tag)):
                inputs = prim.findall("c:input", ns) or prim.findall("input")
                stride = max((int(inp.get("offset", "0")) for inp in inputs), default=0) + 1
                v_offset = 0
                for inp in inputs:
                    if inp.get("semantic") == "VERTEX":
                        v_offset = int(inp.get("offset", "0"))
                p_el = prim.find("c:p", ns) or prim.find("p")
                if p_el is None or not p_el.text:
                    continue
                idx_vals = [int(x) for x in p_el.text.split()]
                if prim_tag == "triangles":
                    t_indices = [idx_vals[i + v_offset] for i in range(0, len(idx_vals), stride)]
                    for i in range(0, len(t_indices) - 2, 3):
                        faces.append((t_indices[i], t_indices[i + 1], t_indices[i + 2]))
                else:
                    vcount_el = prim.find("c:vcount", ns) or prim.find("vcount")
                    if vcount_el is not None and vcount_el.text:
                        cursor = 0
                        for vc in (int(x) for x in vcount_el.text.split()):
                            poly = []
                            for k in range(vc):
                                poly.append(idx_vals[(cursor + k) * stride + v_offset])
                            cursor += vc
                            for k in range(1, len(poly) - 1):
                                faces.append((poly[0], poly[k], poly[k + 1]))
        if verts and faces:
            model.parts.append(MeshPart(name=name, vertices=verts, faces=faces))
    return model


def _probe_blender_or_fbx(file_path: Path) -> ParsedModel:
    """When Blender/FBX is uploaded without running headless Blender yet, build a clean
    metadata profile so the user immediately sees the file is ready for Blender automation.
    """
    ext = file_path.suffix.lower()
    size_mb = file_path.stat().st_size / (1024 * 1024)
    model = ParsedModel(
        file_path=str(file_path),
        file_name=file_path.name,
        extension=ext,
        requires_blender=True,
    )
    if ext == ".blend":
        header = file_path.read_bytes()[:16]
        if header.startswith(b"BLENDER"):
            ver_str = header[9:12].decode("ascii", errors="ignore")
            model.notes.append(f"تم التعرف على ملف Blender أصلي (الإصدار تقريباً {ver_str[0]}.{ver_str[1:] if len(ver_str) > 1 else 'x'}) — الحجم {size_mb:.2f} MB.")
        else:
            model.notes.append(f"تم التعرف على ملف Blender مضغوط/حديث — الحجم {size_mb:.2f} MB.")
        model.warnings.append("ملفات .blend تُستخرج وتُصدَّر تلقائياً عبر Blender + Sollumz (أو يمكنك تصديرها كـ .glb/.obj للمعاينة الفورية داخل التطبيق).")
    else:
        model.notes.append(f"تم استلام ملف FBX ({size_mb:.2f} MB) وجاهز للمعالجة عبر سكربت Blender التلقائي.")
        model.warnings.append("لمعاينة الأجزاء فوراً بدون Blender، استخدم .glb أو .obj أو ثبّت Blender من تبويب الأدوات.")
    return model


def _build_keyword_rules() -> List[Tuple[str, List[str], float]]:
    return [
        ("wheel_lf", ["wheel_lf", "wheelfl", "wheel_fl", "tire_lf", "tire_fl", "fr_l_wheel", "front_left_wheel", "fl_wheel", "rim_fl"], 0.96),
        ("wheel_rf", ["wheel_rf", "wheelfr", "wheel_fr", "tire_rf", "tire_fr", "fr_r_wheel", "front_right_wheel", "fr_wheel", "rim_fr"], 0.96),
        ("wheel_lr", ["wheel_lr", "wheelrl", "wheel_rl", "tire_lr", "tire_rl", "rear_left_wheel", "rl_wheel", "rim_rl"], 0.96),
        ("wheel_rr", ["wheel_rr", "wheelrr", "wheel_rr", "tire_rr", "tire_rr", "rear_right_wheel", "rr_wheel", "rim_rr"], 0.96),
        ("door_dside_f", ["door_dside_f", "door_lf", "door_fl", "front_left_door", "door_l_front", "door_driver"], 0.94),
        ("door_pside_f", ["door_pside_f", "door_rf", "door_fr", "front_right_door", "door_r_front", "door_passenger"], 0.94),
        ("door_dside_r", ["door_dside_r", "door_lr", "door_rl", "rear_left_door", "door_l_rear"], 0.94),
        ("door_pside_r", ["door_pside_r", "door_rr", "door_r_rear", "rear_right_door"], 0.94),
        ("windscreen_r", ["windscreen_r", "windshield_r", "rear_glass", "rear_wind", "backlight"], 0.92),
        ("windscreen", ["windscreen", "windshield", "front_glass", "glass_f"], 0.90),
        ("window_lf", ["window_lf", "window_fl", "glass_fl", "glass_lf"], 0.88),
        ("window_rf", ["window_rf", "window_fr", "glass_fr", "glass_rf"], 0.88),
        ("window_lr", ["window_lr", "window_rl", "glass_rl", "glass_lr"], 0.88),
        ("window_rr", ["window_rr", "glass_rr"], 0.88),
        ("bonnet", ["bonnet", "hood", "engine_cover", "frunk"], 0.93),
        ("boot", ["boot", "trunk", "tailgate", "hatch"], 0.93),
        ("bumper_f", ["bumper_f", "front_bumper", "f_bumper", "splitter"], 0.88),
        ("bumper_r", ["bumper_r", "rear_bumper", "r_bumper", "diffuser"], 0.88),
        ("spoiler", ["spoiler", "wing", "rear_wing"], 0.90),
        ("headlight_l", ["headlight_l", "headlamp_l", "hl_l", "light_fl"], 0.90),
        ("headlight_r", ["headlight_r", "headlamp_r", "hl_r", "light_fr"], 0.90),
        ("taillight_l", ["taillight_l", "taillamp_l", "tl_l", "light_rl", "brake_l"], 0.90),
        ("taillight_r", ["taillight_r", "taillamp_r", "tl_r", "light_rr", "brake_r"], 0.90),
        ("steeringwheel", ["steering", "steer_wheel", "steeringwheel", "wheel_steer"], 0.93),
        ("exhaust", ["exhaust", "muffler", "tailpipe", "pipe_rear"], 0.90),
        ("bodyshell", ["bodyshell", "body_shell", "shell", "exterior_body"], 0.85),
        ("interior", ["interior", "cabin", "dashboard", "dash", "seat", "console", "carpet"], 0.82),
        ("chassis", ["chassis", "body", "car_body", "frame", "hull", "paint", "base"], 0.72),
    ]


_KEYWORD_RULES = _build_keyword_rules()


def classify_parts(model: ParsedModel) -> None:
    """Auto-classify every mesh part into GTA V vehicle bones using name rules
    plus 3D spatial quadrant detection for generic wheels/doors/lights.
    """
    if not model.parts:
        return

    for p in model.parts:
        p.compute_bounds()

    # Global bounding box
    all_min = (
        min(p.bbox_min[0] for p in model.parts),
        min(p.bbox_min[1] for p in model.parts),
        min(p.bbox_min[2] for p in model.parts),
    )
    all_max = (
        max(p.bbox_max[0] for p in model.parts),
        max(p.bbox_max[1] for p in model.parts),
        max(p.bbox_max[2] for p in model.parts),
    )
    cx = (all_min[0] + all_max[0]) * 0.5
    cy = (all_min[1] + all_max[1]) * 0.5
    cz = (all_min[2] + all_max[2]) * 0.5
    dims = (all_max[0] - all_min[0], all_max[1] - all_min[1], all_max[2] - all_min[2])

    model.bbox_min = all_min
    model.bbox_max = all_max
    model.dimensions = dims
    model.total_vertices = sum(len(p.vertices) for p in model.parts)
    model.total_triangles = sum(len(p.faces) for p in model.parts)

    # Estimate scale factor to typical car length ~4.55m
    horiz_max = max(dims[0], dims[1], 1e-6)
    if horiz_max > 1000:
        model.suggested_scale = round(4.55 / horiz_max, 5)
        model.notes.append("يبدو أن الموديل بوحدة المليمتر (mm) — تم اقتراح تصغير تلقائي ليناسب حجم GTA V.")
    elif horiz_max > 50:
        model.suggested_scale = round(4.55 / horiz_max, 4)
        model.notes.append("يبدو أن الموديل بوحدة السنتيمتر (cm) — تم اقتراح تصغير تلقائي ليناسب حجم GTA V.")
    elif horiz_max < 1.2:
        model.suggested_scale = round(4.55 / horiz_max, 3)
        model.notes.append("حجم الموديل صغير جداً — تم اقتراح تكبير تلقائي.")
    else:
        model.suggested_scale = 1.0

    # Forward axis heuristic (car length is longer than width)
    if dims[1] >= dims[0]:
        model.detected_forward_axis = "+Y"
    else:
        model.detected_forward_axis = "+X"
        model.notes.append("المحور الأطول للموديل هو X — يُنصح بتفعيل تدوير 90° لمطابقة اتجاه GTA V (+Y للأمام).")

    # Pass 1: exact/keyword matching
    unassigned_wheels: List[MeshPart] = []
    unassigned_doors: List[MeshPart] = []
    unassigned_headlights: List[MeshPart] = []
    unassigned_taillights: List[MeshPart] = []

    for p in model.parts:
        token_name = _normalize_name(p.name)
        token_mat = _normalize_name(p.material_name)
        combined = f"{token_name}_{token_mat}"

        matched = False
        for gta_id, keywords, conf in _KEYWORD_RULES:
            if any(kw in token_name for kw in keywords):
                p.gta_part = gta_id
                p.confidence = conf
                p.detection_reason = "name_match"
                matched = True
                break
        if matched:
            continue

        # Generic wheel/tire/rim detected -> use 3D quadrant
        if any(w in combined for w in ("wheel", "tire", "tyre", "rim", "brake_disc", "caliper")):
            unassigned_wheels.append(p)
            continue
        if any(d in token_name for d in ("door", "باب")):
            unassigned_doors.append(p)
            continue
        if any(h in combined for h in ("headlight", "headlamp", "front_light")):
            unassigned_headlights.append(p)
            continue
        if any(t in combined for t in ("taillight", "taillamp", "rear_light", "brake_light")):
            unassigned_taillights.append(p)
            continue
        if any(g in combined for g in ("glass", "window", "windshield", "windscreen")):
            if p.center[1] > cy + dims[1] * 0.12:
                p.gta_part = "windscreen"
            elif p.center[1] < cy - dims[1] * 0.12:
                p.gta_part = "windscreen_r"
            else:
                p.gta_part = "window_lf" if p.center[0] < cx else "window_rf"
            p.confidence = 0.72
            p.detection_reason = "spatial_glass"
            continue

        # Default fallback
        p.gta_part = "chassis"
        p.confidence = 0.45
        p.detection_reason = "default"

    # Pass 2: spatial assignment for generic wheels
    for p in unassigned_wheels:
        is_left = p.center[0] < cx
        is_front = (p.center[1] >= cy) if dims[1] >= dims[0] else (p.center[0] >= cx)
        if dims[1] < dims[0]:
            is_left = p.center[1] > cy
        if is_front and is_left:
            p.gta_part = "wheel_lf"
        elif is_front and not is_left:
            p.gta_part = "wheel_rf"
        elif not is_front and is_left:
            p.gta_part = "wheel_lr"
        else:
            p.gta_part = "wheel_rr"
        p.confidence = 0.85
        p.detection_reason = "spatial_quadrant"

    for p in unassigned_doors:
        is_left = p.center[0] < cx
        is_front = p.center[1] >= cy - dims[1] * 0.05
        if is_front and is_left:
            p.gta_part = "door_dside_f"
        elif is_front and not is_left:
            p.gta_part = "door_pside_f"
        elif not is_front and is_left:
            p.gta_part = "door_dside_r"
        else:
            p.gta_part = "door_pside_r"
        p.confidence = 0.80
        p.detection_reason = "spatial_quadrant"

    for p in unassigned_headlights:
        p.gta_part = "headlight_l" if p.center[0] < cx else "headlight_r"
        p.confidence = 0.82
        p.detection_reason = "spatial_side"

    for p in unassigned_taillights:
        p.gta_part = "taillight_l" if p.center[0] < cx else "taillight_r"
        p.confidence = 0.82
        p.detection_reason = "spatial_side"

    # Polygon warnings for FiveM performance
    if model.total_triangles > 250000:
        model.warnings.append(
            f"عدد المضلعات مرتفع جداً ({model.total_triangles:,} مثلث) — قد يسبب ثقل في السيرفر. يُنصح بتفعيل تقليل LOD."
        )
    elif model.total_triangles > 150000:
        model.warnings.append(
            f"عدد المضلعات مرتفع نسبياً ({model.total_triangles:,} مثلث) — يُفضل إنشاء نسخة LOD منخفضة."
        )


def parse_model_file(file_path: str | Path) -> ParsedModel:
    path = Path(file_path)
    ext = path.suffix.lower()
    if ext == ".obj":
        model = _parse_obj(path)
    elif ext in (".glb", ".gltf"):
        model = _parse_gltf_or_glb(path)
    elif ext == ".stl":
        model = _parse_stl(path)
    elif ext == ".dae":
        model = _parse_dae(path)
    elif ext in (".blend", ".fbx"):
        model = _probe_blender_or_fbx(path)
    else:
        raise ValueError(f"Unsupported 3D format: {ext}")
    if model.parts:
        classify_parts(model)
    return model


def build_preview_payload(model: ParsedModel, max_tris_total: int = 18000) -> Dict[str, Any]:
    """Build a compact JSON representation suitable for instant 60fps 3D canvas preview."""
    if not model.parts:
        return {
            "fileName": model.file_name,
            "extension": model.extension,
            "requiresBlender": model.requires_blender,
            "totalVertices": model.total_vertices,
            "totalTriangles": model.total_triangles,
            "dimensions": list(model.dimensions),
            "suggestedScale": model.suggested_scale,
            "detectedForwardAxis": model.detected_forward_axis,
            "warnings": model.warnings,
            "notes": model.notes,
            "textures": [{"name": t.name, "role": t.role} for t in model.textures],
            "parts": [],
            "bounds": {"min": [-1, -2.2, 0], "max": [1, 2.2, 1.4], "center": [0, 0, 0.7]},
        }

    total_tris = max(model.total_triangles, 1)
    # Normalize preview coordinates around center so camera frames any car cleanly
    bx0, by0, bz0 = model.bbox_min
    bx1, by1, bz1 = model.bbox_max
    cx = (bx0 + bx1) * 0.5
    cy = (by0 + by1) * 0.5
    cz = bz0  # keep wheels grounded at z=0 in preview
    max_span = max(bx1 - bx0, by1 - by0, bz1 - bz0, 1e-6)
    norm_scale = 4.6 / max_span

    preview_parts: List[Dict[str, Any]] = []
    for p in model.parts:
        stride = max(1, math.ceil(len(p.faces) * (total_tris / max_tris_total))) if total_tris > max_tris_total else 1
        sampled_faces = p.faces[::stride]
        # Remap used vertices to keep payload tiny
        used: Dict[int, int] = {}
        flat_verts: List[float] = []
        flat_faces: List[int] = []
        for f in sampled_faces:
            remapped = []
            for vi in f:
                if vi not in used:
                    used[vi] = len(flat_verts) // 3
                    vx, vy, vz = p.vertices[vi]
                    flat_verts.extend([
                        round((vx - cx) * norm_scale, 4),
                        round((vy - cy) * norm_scale, 4),
                        round((vz - cz) * norm_scale, 4),
                    ])
                remapped.append(used[vi])
            flat_faces.extend(remapped)

        pcx, pcy, pcz = p.center
        preview_parts.append({
            "name": p.name,
            "material": p.material_name,
            "gtaPart": p.gta_part,
            "confidence": round(p.confidence, 2),
            "detectionReason": p.detection_reason,
            "color": PART_COLOR_MAP.get(p.gta_part, "#94a3b8"),
            "matColor": [round(c, 3) for c in p.color_rgb],
            "verticesCount": len(p.vertices),
            "trianglesCount": len(p.faces),
            "center": [
                round((pcx - cx) * norm_scale, 3),
                round((pcy - cy) * norm_scale, 3),
                round((pcz - cz) * norm_scale, 3),
            ],
            "verts": flat_verts,
            "faces": flat_faces,
        })

    return {
        "fileName": model.file_name,
        "extension": model.extension,
        "requiresBlender": model.requires_blender,
        "totalVertices": model.total_vertices,
        "totalTriangles": model.total_triangles,
        "dimensions": [round(d, 3) for d in model.dimensions],
        "suggestedScale": model.suggested_scale,
        "detectedForwardAxis": model.detected_forward_axis,
        "warnings": model.warnings,
        "notes": model.notes,
        "textures": [{"name": t.name, "role": t.role} for t in model.textures],
        "parts": preview_parts,
        "bounds": {
            "min": [round((bx0 - cx) * norm_scale, 3), round((by0 - cy) * norm_scale, 3), 0.0],
            "max": [round((bx1 - cx) * norm_scale, 3), round((by1 - cy) * norm_scale, 3), round((bz1 - cz) * norm_scale, 3)],
            "center": [0.0, 0.0, round(((bz1 - bz0) * 0.5) * norm_scale, 3)],
        },
    }
