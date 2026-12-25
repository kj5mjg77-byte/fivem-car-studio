"""Configuration, persistent user settings, GTA V bone definitions, and vehicle presets."""

from __future__ import annotations

import json
import os
import platform
import sys
from pathlib import Path
from typing import Any, Dict, List

if getattr(sys, "frozen", False):
    # Writable folders live beside FiveMCarStudio.exe
    BASE_DIR = Path(sys.executable).resolve().parent
    # Read-only bundled resources live inside PyInstaller's _MEIPASS folder
    BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", BASE_DIR))
else:
    BASE_DIR = Path(__file__).resolve().parent.parent
    BUNDLE_DIR = BASE_DIR

UPLOADS_DIR = BASE_DIR / "workspace_uploads"
OUTPUTS_DIR = BASE_DIR / "workspace_outputs"
SAMPLES_DIR = BASE_DIR / "samples"
TOOLS_DIR = BUNDLE_DIR / "tools"
FRONTEND_DIR = BUNDLE_DIR / "frontend"
SETTINGS_FILE = BASE_DIR / "settings.json"

for _d in (UPLOADS_DIR, OUTPUTS_DIR, SAMPLES_DIR):
    _d.mkdir(parents=True, exist_ok=True)
if not getattr(sys, "frozen", False):
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    FRONTEND_DIR.mkdir(parents=True, exist_ok=True)

SUPPORTED_EXTENSIONS = {".blend", ".fbx", ".obj", ".glb", ".gltf", ".dae", ".stl"}

# Standard GTA V / FiveM vehicle bone/part definitions
GTA_VEHICLE_PARTS: List[Dict[str, str]] = [
    {"id": "chassis", "label_ar": "الهيكل الأساسي", "label_en": "Chassis / Body", "color": "#f59e0b", "category": "body"},
    {"id": "bodyshell", "label_ar": "البدن الخارجي", "label_en": "Body Shell", "color": "#fb923c", "category": "body"},
    {"id": "wheel_lf", "label_ar": "عجلة أمامي يسار", "label_en": "Wheel Front Left", "color": "#38bdf8", "category": "wheel"},
    {"id": "wheel_rf", "label_ar": "عجلة أمامي يمين", "label_en": "Wheel Front Right", "color": "#0ea5e9", "category": "wheel"},
    {"id": "wheel_lr", "label_ar": "عجلة خلفي يسار", "label_en": "Wheel Rear Left", "color": "#06b6d4", "category": "wheel"},
    {"id": "wheel_rr", "label_ar": "عجلة خلفي يمين", "label_en": "Wheel Rear Right", "color": "#22d3ee", "category": "wheel"},
    {"id": "door_dside_f", "label_ar": "باب أمامي يسار (السائق)", "label_en": "Door Front Left", "color": "#10b981", "category": "door"},
    {"id": "door_pside_f", "label_ar": "باب أمامي يمين (الراكب)", "label_en": "Door Front Right", "color": "#34d399", "category": "door"},
    {"id": "door_dside_r", "label_ar": "باب خلفي يسار", "label_en": "Door Rear Left", "color": "#059669", "category": "door"},
    {"id": "door_pside_r", "label_ar": "باب خلفي يمين", "label_en": "Door Rear Right", "color": "#6ee7b7", "category": "door"},
    {"id": "bonnet", "label_ar": "الكبوت (غطاء المحرك)", "label_en": "Bonnet / Hood", "color": "#eab308", "category": "panel"},
    {"id": "boot", "label_ar": "الشنطة الخلفية", "label_en": "Boot / Trunk", "color": "#facc15", "category": "panel"},
    {"id": "bumper_f", "label_ar": "الصدام الأمامي", "label_en": "Front Bumper", "color": "#f97316", "category": "panel"},
    {"id": "bumper_r", "label_ar": "الصدام الخلفي", "label_en": "Rear Bumper", "color": "#ea580c", "category": "panel"},
    {"id": "spoiler", "label_ar": "الجناح الخلفي", "label_en": "Spoiler / Wing", "color": "#ef4444", "category": "panel"},
    {"id": "windscreen", "label_ar": "الزجاج الأمامي", "label_en": "Windscreen (Front)", "color": "#93c5fd", "category": "glass"},
    {"id": "windscreen_r", "label_ar": "الزجاج الخلفي", "label_en": "Windscreen (Rear)", "color": "#60a5fa", "category": "glass"},
    {"id": "window_lf", "label_ar": "نافذة أمامي يسار", "label_en": "Window Front Left", "color": "#7dd3fc", "category": "glass"},
    {"id": "window_rf", "label_ar": "نافذة أمامي يمين", "label_en": "Window Front Right", "color": "#7dd3fc", "category": "glass"},
    {"id": "window_lr", "label_ar": "نافذة خلفي يسار", "label_en": "Window Rear Left", "color": "#7dd3fc", "category": "glass"},
    {"id": "window_rr", "label_ar": "نافذة خلفي يمين", "label_en": "Window Rear Right", "color": "#7dd3fc", "category": "glass"},
    {"id": "headlight_l", "label_ar": "شمعة أمامية يسار", "label_en": "Headlight Left", "color": "#fef08a", "category": "light"},
    {"id": "headlight_r", "label_ar": "شمعة أمامية يمين", "label_en": "Headlight Right", "color": "#fef08a", "category": "light"},
    {"id": "taillight_l", "label_ar": "اسطب خلفي يسار", "label_en": "Taillight Left", "color": "#f87171", "category": "light"},
    {"id": "taillight_r", "label_ar": "اسطب خلفي يمين", "label_en": "Taillight Right", "color": "#f87171", "category": "light"},
    {"id": "steeringwheel", "label_ar": "الدركسون (المقود)", "label_en": "Steering Wheel", "color": "#a3e635", "category": "interior"},
    {"id": "interior", "label_ar": "الداخلية", "label_en": "Interior / Cabin", "color": "#94a3b8", "category": "interior"},
    {"id": "exhaust", "label_ar": "العادم (الشكمان)", "label_en": "Exhaust", "color": "#cbd5e1", "category": "misc"},
    {"id": "extra_1", "label_ar": "إضافة (Extra 1)", "label_en": "Extra 1", "color": "#d4d4d8", "category": "misc"},
    {"id": "ignore", "label_ar": "تجاهل / عدم تصدير", "label_en": "Ignore / Skip", "color": "#475569", "category": "misc"},
]

PART_COLOR_MAP: Dict[str, str] = {p["id"]: p["color"] for p in GTA_VEHICLE_PARTS}

# Handling & vehicles.meta presets calibrated to GTA V units
VEHICLE_PRESETS: Dict[str, Dict[str, Any]] = {
    "SPORT": {
        "label_ar": "رياضية (Sport)",
        "label_en": "Sports Car",
        "vehicleClass": "VC_SPORT",
        "audioNameHash": "ELEGY",
        "layout": "LAYOUT_LOW",
        "wheelType": "VWT_SPORT",
        "fMass": 1480.0,
        "fInitialDragCoeff": 7.5,
        "fDriveBiasFront": 0.25,
        "nInitialDriveGears": 6,
        "fInitialDriveForce": 0.34,
        "fInitialDriveMaxFlatVel": 158.0,
        "fBrakeForce": 0.95,
        "fBrakeBiasFront": 0.62,
        "fHandBrakeForce": 0.72,
        "fSteeringLock": 38.0,
        "fTractionCurveMax": 2.45,
        "fTractionCurveMin": 2.15,
        "fSuspensionForce": 2.6,
        "fSuspensionRaise": 0.0,
        "fAntiRollBarForce": 0.85,
        "fCentreOfMassOffsetZ": -0.05,
        "sirenSettings": 0,
    },
    "SUPER": {
        "label_ar": "سوبر كار (Super)",
        "label_en": "Supercar / Hypercar",
        "vehicleClass": "VC_SUPER",
        "audioNameHash": "ZENTORNO",
        "layout": "LAYOUT_LOW",
        "wheelType": "VWT_HIEND",
        "fMass": 1350.0,
        "fInitialDragCoeff": 6.8,
        "fDriveBiasFront": 0.30,
        "nInitialDriveGears": 7,
        "fInitialDriveForce": 0.42,
        "fInitialDriveMaxFlatVel": 176.0,
        "fBrakeForce": 1.15,
        "fBrakeBiasFront": 0.60,
        "fHandBrakeForce": 0.75,
        "fSteeringLock": 37.0,
        "fTractionCurveMax": 2.75,
        "fTractionCurveMin": 2.45,
        "fSuspensionForce": 2.9,
        "fSuspensionRaise": -0.02,
        "fAntiRollBarForce": 0.95,
        "fCentreOfMassOffsetZ": -0.08,
        "sirenSettings": 0,
    },
    "SEDAN": {
        "label_ar": "سيدان (Sedan)",
        "label_en": "Sedan",
        "vehicleClass": "VC_SEDAN",
        "audioNameHash": "TAILGATER",
        "layout": "LAYOUT_STANDARD",
        "wheelType": "VWT_SPORT",
        "fMass": 1680.0,
        "fInitialDragCoeff": 8.5,
        "fDriveBiasFront": 0.65,
        "nInitialDriveGears": 6,
        "fInitialDriveForce": 0.27,
        "fInitialDriveMaxFlatVel": 140.0,
        "fBrakeForce": 0.80,
        "fBrakeBiasFront": 0.65,
        "fHandBrakeForce": 0.60,
        "fSteeringLock": 40.0,
        "fTractionCurveMax": 2.15,
        "fTractionCurveMin": 1.90,
        "fSuspensionForce": 2.2,
        "fSuspensionRaise": 0.0,
        "fAntiRollBarForce": 0.65,
        "fCentreOfMassOffsetZ": 0.0,
        "sirenSettings": 0,
    },
    "SUV": {
        "label_ar": "جيب / دفع رباعي (SUV)",
        "label_en": "SUV / 4x4",
        "vehicleClass": "VC_SUV",
        "audioNameHash": "BALLER",
        "layout": "LAYOUT_STANDARD",
        "wheelType": "VWT_SUV",
        "fMass": 2350.0,
        "fInitialDragCoeff": 10.5,
        "fDriveBiasFront": 0.45,
        "nInitialDriveGears": 6,
        "fInitialDriveForce": 0.28,
        "fInitialDriveMaxFlatVel": 134.0,
        "fBrakeForce": 0.78,
        "fBrakeBiasFront": 0.62,
        "fHandBrakeForce": 0.55,
        "fSteeringLock": 40.0,
        "fTractionCurveMax": 2.05,
        "fTractionCurveMin": 1.78,
        "fSuspensionForce": 2.0,
        "fSuspensionRaise": 0.06,
        "fAntiRollBarForce": 0.55,
        "fCentreOfMassOffsetZ": 0.05,
        "sirenSettings": 0,
    },
    "MUSCLE": {
        "label_ar": "عضلات أمريكية (Muscle)",
        "label_en": "Muscle Car",
        "vehicleClass": "VC_MUSCLE",
        "audioNameHash": "DOMINATOR",
        "layout": "LAYOUT_STANDARD",
        "wheelType": "VWT_MUSCLE",
        "fMass": 1750.0,
        "fInitialDragCoeff": 9.0,
        "fDriveBiasFront": 0.0,
        "nInitialDriveGears": 6,
        "fInitialDriveForce": 0.36,
        "fInitialDriveMaxFlatVel": 152.0,
        "fBrakeForce": 0.82,
        "fBrakeBiasFront": 0.64,
        "fHandBrakeForce": 0.80,
        "fSteeringLock": 42.0,
        "fTractionCurveMax": 2.12,
        "fTractionCurveMin": 1.80,
        "fSuspensionForce": 2.3,
        "fSuspensionRaise": 0.01,
        "fAntiRollBarForce": 0.60,
        "fCentreOfMassOffsetZ": -0.02,
        "sirenSettings": 0,
    },
    "OFFROAD": {
        "label_ar": "أوف رود / بر (Off-Road)",
        "label_en": "Off-Road / Desert",
        "vehicleClass": "VC_OFF_ROAD",
        "audioNameHash": "SANDKING",
        "layout": "LAYOUT_STANDARD",
        "wheelType": "VWT_OFFROAD",
        "fMass": 2500.0,
        "fInitialDragCoeff": 11.2,
        "fDriveBiasFront": 0.50,
        "nInitialDriveGears": 5,
        "fInitialDriveForce": 0.31,
        "fInitialDriveMaxFlatVel": 128.0,
        "fBrakeForce": 0.72,
        "fBrakeBiasFront": 0.60,
        "fHandBrakeForce": 0.65,
        "fSteeringLock": 42.0,
        "fTractionCurveMax": 2.18,
        "fTractionCurveMin": 1.92,
        "fSuspensionForce": 1.85,
        "fSuspensionRaise": 0.14,
        "fAntiRollBarForce": 0.40,
        "fCentreOfMassOffsetZ": 0.04,
        "sirenSettings": 0,
    },
    "DRIFT": {
        "label_ar": "درفت وهجولة (Drift)",
        "label_en": "Drift Spec",
        "vehicleClass": "VC_SPORT",
        "audioNameHash": "JESTER",
        "layout": "LAYOUT_LOW",
        "wheelType": "VWT_TUNER",
        "fMass": 1420.0,
        "fInitialDragCoeff": 7.8,
        "fDriveBiasFront": 0.0,
        "nInitialDriveGears": 6,
        "fInitialDriveForce": 0.38,
        "fInitialDriveMaxFlatVel": 148.0,
        "fBrakeForce": 0.88,
        "fBrakeBiasFront": 0.58,
        "fHandBrakeForce": 1.15,
        "fSteeringLock": 54.0,
        "fTractionCurveMax": 1.82,
        "fTractionCurveMin": 1.52,
        "fSuspensionForce": 2.7,
        "fSuspensionRaise": -0.02,
        "fAntiRollBarForce": 0.90,
        "fCentreOfMassOffsetZ": -0.06,
        "sirenSettings": 0,
    },
    "POLICE": {
        "label_ar": "شرطة / دورية (Emergency)",
        "label_en": "Police / Emergency",
        "vehicleClass": "VC_EMERGENCY",
        "audioNameHash": "POLICE",
        "layout": "LAYOUT_STANDARD",
        "wheelType": "VWT_SPORT",
        "fMass": 1850.0,
        "fInitialDragCoeff": 8.2,
        "fDriveBiasFront": 0.35,
        "nInitialDriveGears": 6,
        "fInitialDriveForce": 0.35,
        "fInitialDriveMaxFlatVel": 156.0,
        "fBrakeForce": 0.98,
        "fBrakeBiasFront": 0.62,
        "fHandBrakeForce": 0.78,
        "fSteeringLock": 40.0,
        "fTractionCurveMax": 2.40,
        "fTractionCurveMin": 2.10,
        "fSuspensionForce": 2.5,
        "fSuspensionRaise": 0.02,
        "fAntiRollBarForce": 0.80,
        "fCentreOfMassOffsetZ": -0.02,
        "sirenSettings": 1,
    },
    "VAN": {
        "label_ar": "فان / نقل (Van)",
        "label_en": "Van / Utility",
        "vehicleClass": "VC_VAN",
        "audioNameHash": "SPEEDO",
        "layout": "LAYOUT_VAN",
        "wheelType": "VWT_SUV",
        "fMass": 2650.0,
        "fInitialDragCoeff": 12.0,
        "fDriveBiasFront": 0.0,
        "nInitialDriveGears": 5,
        "fInitialDriveForce": 0.24,
        "fInitialDriveMaxFlatVel": 118.0,
        "fBrakeForce": 0.68,
        "fBrakeBiasFront": 0.65,
        "fHandBrakeForce": 0.55,
        "fSteeringLock": 40.0,
        "fTractionCurveMax": 1.92,
        "fTractionCurveMin": 1.68,
        "fSuspensionForce": 2.1,
        "fSuspensionRaise": 0.04,
        "fAntiRollBarForce": 0.55,
        "fCentreOfMassOffsetZ": 0.10,
        "sirenSettings": 0,
    },
}

DEFAULT_SETTINGS: Dict[str, Any] = {
    "language": "ar",
    "blender_path": "",
    "sollumz_path": "",
    "codewalker_dir": "",
    "texconv_path": "",
    "default_output_dir": str(OUTPUTS_DIR),
    "default_texture_size": 1024,
    "auto_run_blender": True,
    "auto_run_codewalker": True,
}


def load_settings() -> Dict[str, Any]:
    data = dict(DEFAULT_SETTINGS)
    if SETTINGS_FILE.exists():
        try:
            saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                data.update({k: v for k, v in saved.items() if k in DEFAULT_SETTINGS})
        except Exception:
            pass
    return data


def save_settings(updates: Dict[str, Any]) -> Dict[str, Any]:
    current = load_settings()
    for key, val in updates.items():
        if key in DEFAULT_SETTINGS:
            current[key] = val
    SETTINGS_FILE.write_text(json.dumps(current, indent=2, ensure_ascii=False), encoding="utf-8")
    return current


def get_os_info() -> Dict[str, str]:
    return {
        "system": platform.system(),
        "release": platform.release(),
        "python": platform.python_version(),
        "cwd": os.getcwd(),
    }
