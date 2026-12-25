"""FiveM Car Studio — Native PC Desktop Application Launcher (EXE-ready).

Starts the local FastAPI engine on a free port and opens the studio in:
1) A native desktop window (pywebview / WebView2 on Windows), if installed
2) Otherwise Microsoft Edge / Google Chrome frameless --app desktop window
3) Otherwise the default browser
"""

from __future__ import annotations

import os
import platform
import shutil
import socket
import subprocess
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path

import uvicorn

if getattr(sys, "frozen", False):
    ROOT_DIR = Path(sys.executable).resolve().parent
else:
    ROOT_DIR = Path(__file__).resolve().parent
    if str(ROOT_DIR) not in sys.path:
        sys.path.insert(0, str(ROOT_DIR))


def _ensure_safe_stdio() -> None:
    """In PyInstaller --windowed builds on Windows, sys.stdout/sys.stderr are None.
    Redirect them to a log file next to the .exe so Uvicorn and print() never crash.
    """
    if sys.stdout is None or sys.stderr is None:
        log_path = ROOT_DIR / "fivem_car_studio.log"
        try:
            log_file = open(log_path, "a", encoding="utf-8", buffering=1)
        except OSError:
            log_file = open(os.devnull, "w", encoding="utf-8")
        if sys.stdout is None:
            sys.stdout = log_file
        if sys.stderr is None:
            sys.stderr = log_file


def _show_error_dialog(title: str, message: str) -> None:
    if platform.system() == "Windows":
        try:
            import ctypes

            ctypes.windll.user32.MessageBoxW(0, message, title, 0x10)
            return
        except Exception:
            pass
    print(f"[{title}] {message}", file=sys.stderr, flush=True)


def find_free_port(preferred: int = 8765) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", preferred))
            return preferred
        except OSError:
            s.bind(("127.0.0.1", 0))
            return int(s.getsockname()[1])


def start_server(port: int) -> uvicorn.Server:
    # Direct import ensures PyInstaller bundles server + backend cleanly
    from server import app

    config = uvicorn.Config(
        app=app,
        host="127.0.0.1",
        port=port,
        log_level="warning",
        log_config=None,
        access_log=False,
    )
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    for _ in range(60):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                break
        except OSError:
            time.sleep(0.1)
    return server


def find_app_browser() -> str | None:
    sys_name = platform.system()
    if sys_name == "Windows":
        candidates = [
            Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Microsoft/Edge/Application/msedge.exe",
            Path(os.environ.get("PROGRAMFILES", "")) / "Microsoft/Edge/Application/msedge.exe",
            Path(os.environ.get("PROGRAMFILES", "")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
        ]
        for c in candidates:
            if c.exists():
                return str(c)
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        found = shutil.which(name)
        if found:
            return found
    return None


def main() -> None:
    _ensure_safe_stdio()
    port = find_free_port(8765)
    url = f"http://127.0.0.1:{port}"
    print(f"[FiveM Car Studio] Starting desktop engine at {url} ...", flush=True)
    server = start_server(port)

    # 1) Try native desktop window (pywebview / WebView2 on Windows)
    try:
        import webview  # type: ignore

        webview.create_window(
            "FiveM Car Studio — محول السيارات إلى فايف إم",
            url,
            width=1360,
            height=840,
            min_size=(1024, 680),
            background_color="#0d1117",
        )
        webview.start()
        server.should_exit = True
        return
    except Exception as exc:
        print(f"[FiveM Car Studio] pywebview unavailable, using app-mode window: {exc}", flush=True)

    # 2) Fallback: frameless desktop --app mode window (Edge/Chrome)
    browser_exe = find_app_browser()
    if browser_exe:
        proc = subprocess.Popen([
            browser_exe,
            f"--app={url}",
            "--window-size=1360,840",
            "--disable-extensions",
        ])
        try:
            proc.wait()
        except KeyboardInterrupt:
            proc.terminate()
        server.should_exit = True
        return

    # 3) Last fallback: default browser
    webbrowser.open(url)
    print("Press Ctrl+C to stop FiveM Car Studio.", flush=True)
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        server.should_exit = True


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _ensure_safe_stdio()
        err = traceback.format_exc()
        print(err, file=sys.stderr, flush=True)
        _show_error_dialog("FiveM Car Studio Error", f"Failed to launch:\n\n{err[-600:]}")
        sys.exit(1)
