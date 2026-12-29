"""VoxelLive Windows desktop application.

Runs the shared VoxelLive backend locally and displays its dashboard in an
embedded native WebView window. Minecraft Bedrock on a phone can connect to
this PC over the LAN using the displayed WebSocket address.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import socket
import sys
import time
import traceback
import urllib.request
import zipfile
from pathlib import Path

APP_VERSION = "4.0.1"
DASHBOARD_URL = "http://127.0.0.1:8766/"


def _bundle_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parents[1]


def _app_data_root() -> Path:
    roaming = os.environ.get("APPDATA")
    root = Path(roaming) if roaming else Path.home() / "AppData" / "Roaming"
    path = root / "VoxelLive"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _find_lan_ipv4() -> str:
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("192.0.2.1", 9))
        address = probe.getsockname()[0]
        if address and not address.startswith("127."):
            return address
    except OSError:
        pass
    finally:
        probe.close()

    candidates = []
    for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
        address = item[4][0]
        if address and not address.startswith(("127.", "169.254.")):
            candidates.append(address)
    if candidates:
        return candidates[0]
    raise RuntimeError("Tidak menemukan IP LAN. Hubungkan laptop ke Wi-Fi terlebih dahulu.")


def _extract_payload(bundle_root: Path, app_data: Path) -> Path:
    archive_path = bundle_root / "payload" / "app.imy"
    if not archive_path.is_file():
        archive_path = bundle_root / "app" / "src" / "main" / "assets" / "voxel_payload" / "app.imy"
    if not archive_path.is_file():
        raise FileNotFoundError("Payload VoxelLive app.imy tidak ditemukan di paket Windows.")

    runtime = app_data / "runtime" / f"{APP_VERSION}-windows"
    marker = app_data / "runtime" / f"{APP_VERSION}-windows.ready"
    payload_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    if marker.is_file() and marker.read_text(encoding="utf-8").strip() == payload_hash and (runtime / "server.pyc").is_file():
        return runtime

    if runtime.exists():
        shutil.rmtree(runtime)
    runtime.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        for member in archive.infolist():
            destination = (runtime / member.filename).resolve()
            if runtime.resolve() not in destination.parents and destination != runtime.resolve():
                raise RuntimeError(f"Path payload tidak valid: {member.filename}")
        archive.extractall(runtime)
    if not (runtime / "server.pyc").is_file() or not (runtime / "web" / "index.html").is_file():
        raise RuntimeError("Payload VoxelLive tidak lengkap.")
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(payload_hash, encoding="utf-8")
    return runtime


def _wait_for_dashboard(timeout_seconds: float = 35.0) -> bool:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        try:
            request = urllib.request.Request(DASHBOARD_URL, headers={"Cache-Control": "no-cache"})
            with urllib.request.urlopen(request, timeout=1.5) as response:
                if 200 <= response.status < 300:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def _show_error(title: str, message: str) -> None:
    try:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(title, message)
        root.destroy()
    except Exception:
        # In a --windowed build there is no console; this is a last-resort fallback.
        pass


def main() -> int:
    try:
        bundle_root = _bundle_root()
        app_data = _app_data_root()
        runtime_dir = _extract_payload(bundle_root, app_data)
        lan_ip = _find_lan_ipv4()

        os.environ["VOXELLIVE_DESKTOP"] = "1"
        os.environ["VOXELLIVE_MC_HOST"] = lan_ip
        data_dir = app_data / "data"
        data_dir.mkdir(parents=True, exist_ok=True)

        runtime_python = bundle_root / "runtime-python"
        if runtime_python.is_dir():
            sys.path.insert(0, str(runtime_python))
        sys.path.insert(0, str(runtime_dir / "vendor"))
        sys.path.insert(0, str(runtime_dir))
        source_python = bundle_root / "python-src"
        if source_python.is_dir():
            sys.path.insert(0, str(source_python))

        import local_launcher
        status = local_launcher.start(str(runtime_dir), str(bundle_root), str(data_dir))
        print(status)
        print(f"Minecraft on phone: /connect ws://{lan_ip}:6464")

        if not _wait_for_dashboard():
            raise RuntimeError("Server VoxelLive tidak merespons pada 127.0.0.1:8766.")

        # pywebview creates an application window and runs its GUI loop on the main thread.
        import webview
        webview.create_window(
            title=f"VoxelLive {APP_VERSION}",
            url=DASHBOARD_URL,
            width=1360,
            height=900,
            min_size=(1024, 700),
            resizable=True,
            text_select=True,
            zoomable=True,
            background_color="#f5f7fb",
        )
        webview.start(gui="edgechromium", debug=False)
        return 0
    except Exception as exc:
        detail = f"{type(exc).__name__}: {exc}"
        _show_error("VoxelLive tidak dapat dijalankan", detail + "\n\nPastikan Microsoft Edge WebView2 Runtime terpasang dan laptop terhubung ke Wi-Fi.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
