"""FiveM Car Studio — Local FastAPI server powering the desktop app UI."""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend import __version__
from backend.blender_bridge import detect_external_tools
from backend.config import (
    FRONTEND_DIR,
    GTA_VEHICLE_PARTS,
    OUTPUTS_DIR,
    SUPPORTED_EXTENSIONS,
    UPLOADS_DIR,
    VEHICLE_PRESETS,
    get_os_info,
    load_settings,
    save_settings,
)
from backend.converter import run_conversion
from backend.mesh_parser import build_preview_payload, parse_model_file
from backend.sample_car import ensure_sample_car

app = FastAPI(title="FiveM Car Studio", version=__version__)


class ConvertRequest(BaseModel):
    file_path: str
    spawn_name: str
    display_name: str = ""
    make_name: str = "CUSTOM"
    author: str = "FiveM Car Studio"
    preset: str = "SPORT"
    audio_hash: str = ""
    handling: Dict[str, Any] = {}
    part_overrides: Dict[str, str] = {}
    scale_factor: float = 1.0
    rotate_z_deg: float = 0.0
    max_tex_size: int = 1024
    lod_ratio: float = 0.55
    create_zip: bool = True


class SettingsUpdate(BaseModel):
    language: Optional[str] = None
    blender_path: Optional[str] = None
    sollumz_path: Optional[str] = None
    codewalker_dir: Optional[str] = None
    texconv_path: Optional[str] = None
    default_output_dir: Optional[str] = None
    default_texture_size: Optional[int] = None
    auto_run_blender: Optional[bool] = None
    auto_run_codewalker: Optional[bool] = None


class OpenFolderRequest(BaseModel):
    path: str


@app.get("/api/bootstrap")
def api_bootstrap() -> Dict[str, Any]:
    settings = load_settings()
    tools = detect_external_tools(settings)
    return {
        "version": __version__,
        "os": get_os_info(),
        "settings": settings,
        "tools": tools,
        "partsTaxonomy": GTA_VEHICLE_PARTS,
        "presets": VEHICLE_PRESETS,
        "supportedExtensions": sorted(SUPPORTED_EXTENSIONS),
    }


@app.get("/api/tools")
def api_tools() -> Dict[str, Any]:
    return detect_external_tools(load_settings())


@app.post("/api/settings")
def api_save_settings(body: SettingsUpdate) -> Dict[str, Any]:
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    saved = save_settings(updates)
    return {"settings": saved, "tools": detect_external_tools(saved)}


@app.post("/api/upload")
async def api_upload(file: UploadFile = File(...)) -> Dict[str, Any]:
    filename = Path(file.filename or "car.obj").name
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format '{ext}'. Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}",
        )
    job_dir = UPLOADS_DIR / uuid.uuid4().hex[:10]
    job_dir.mkdir(parents=True, exist_ok=True)
    dest = job_dir / filename
    with dest.open("wb") as out:
        shutil.copyfileobj(file.file, out)

    try:
        model = parse_model_file(dest)
        preview = build_preview_payload(model)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Failed to parse 3D file: {exc}")

    return {
        "ok": True,
        "filePath": str(dest),
        "fileSizeBytes": dest.stat().st_size,
        "preview": preview,
    }


@app.post("/api/load-sample")
def api_load_sample() -> Dict[str, Any]:
    sample_path = ensure_sample_car()
    model = parse_model_file(sample_path)
    preview = build_preview_payload(model)
    return {
        "ok": True,
        "filePath": str(sample_path),
        "fileSizeBytes": sample_path.stat().st_size,
        "preview": preview,
    }


@app.post("/api/convert")
def api_convert(body: ConvertRequest) -> Dict[str, Any]:
    try:
        result = run_conversion(body.model_dump())
        return result
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Conversion error: {exc}")


@app.get("/api/download/{filename}")
def api_download(filename: str):
    safe_name = Path(filename).name
    settings = load_settings()
    out_root = Path(settings.get("default_output_dir") or OUTPUTS_DIR)
    zip_path = out_root / safe_name
    if not zip_path.exists():
        raise HTTPException(status_code=404, detail="Archive not found.")
    return FileResponse(path=str(zip_path), filename=safe_name, media_type="application/zip")


@app.post("/api/open-folder")
def api_open_folder(body: OpenFolderRequest) -> Dict[str, Any]:
    target = Path(body.path)
    if not target.exists():
        return {"ok": False, "error": "Folder does not exist."}
    sys_name = platform.system()
    try:
        if sys_name == "Windows":
            os.startfile(str(target))  # type: ignore[attr-defined]
        elif sys_name == "Darwin":
            subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
        return {"ok": True}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


@app.get("/api/history")
def api_history() -> Dict[str, Any]:
    settings = load_settings()
    out_root = Path(settings.get("default_output_dir") or OUTPUTS_DIR)
    items = []
    if out_root.exists():
        for zf in sorted(out_root.glob("*_fivem.zip"), key=lambda p: p.stat().st_mtime, reverse=True)[:15]:
            spawn = zf.name.replace("_fivem.zip", "")
            items.append({
                "spawnName": spawn,
                "zipFileName": zf.name,
                "downloadUrl": f"/api/download/{zf.name}",
                "sizeKb": round(zf.stat().st_size / 1024, 1),
                "folder": str(out_root / spawn),
            })
    return {"items": items}


# Mount static frontend last
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("FIVEM_STUDIO_PORT", "8765"))
    uvicorn.run("server:app", host="127.0.0.1", port=port, reload=False)
