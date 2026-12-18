"""Standalone Windows launcher for SheetPlotter (runs Streamlit in-process)."""

from __future__ import annotations

import argparse
import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path


def _resolve_base_dir() -> Path:
    """Return the unpacked bundle directory when frozen, or repo root otherwise."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent


def _find_available_port(preferred: int) -> int:
    """Return preferred port if free on 127.0.0.1, otherwise pick an ephemeral free port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        if sock.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _open_browser_when_ready(port: int, timeout_seconds: float = 30.0) -> None:
    """Poll localhost TCP port and open the default browser once Streamlit is listening."""
    deadline = time.monotonic() + timeout_seconds
    url = f"http://127.0.0.1:{port}"
    while time.monotonic() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.25)
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                webbrowser.open(url)
                return
        time.sleep(0.25)


def _configure_windows_console() -> None:
    """Set the Windows console title and enable ANSI virtual terminal processing."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleTitleW("SheetPlotter \u2014 by f0rlinux-git")
        enable_vtp = 0x0004
        for std_handle_id in (-11, -12):
            handle = kernel32.GetStdHandle(std_handle_id)
            if handle in (0, -1):
                continue
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | enable_vtp)
    except Exception:
        pass


def main() -> int:
    """Boot the embedded Streamlit server and open SheetPlotter in the browser."""
    _configure_windows_console()
    parser = argparse.ArgumentParser(description="SheetPlotter standalone Windows launcher")
    parser.add_argument("--port", type=int, default=8501, help="Preferred local port (default: 8501)")
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser automatically")
    args, _unknown = parser.parse_known_args()

    base_dir = _resolve_base_dir()
    app_path = base_dir / "app.py"
    if not app_path.exists():
        print(f"Error: Could not find app.py at {app_path}", file=sys.stderr)
        return 1

    if str(base_dir) not in sys.path:
        sys.path.insert(0, str(base_dir))
    os.chdir(base_dir)

    port = _find_available_port(args.port)
    no_browser = args.no_browser or os.environ.get("SHEETPLOTTER_NO_BROWSER", "").strip() == "1"

    print("==================================================")
    print("  SheetPlotter \u2014 Local Standalone Mode")
    print("  Created by : f0rlinux-git")
    print("  GitHub     : https://github.com/f0rlinux-git")
    print("  Repository : https://github.com/f0rlinux-git/SheetPlotter")
    print("--------------------------------------------------")
    print(f"  Local URL  : http://127.0.0.1:{port}")
    print("  Stop       : Press Ctrl+C in this window")
    print("==================================================")

    if not no_browser:
        threading.Thread(
            target=_open_browser_when_ready,
            args=(port,),
            daemon=True,
        ).start()

    from streamlit.web import cli as stcli

    sys.argv = [
        "streamlit",
        "run",
        str(app_path),
        f"--server.port={port}",
        "--server.address=127.0.0.1",
        "--server.headless=true",
        "--global.developmentMode=false",
        "--browser.gatherUsageStats=false",
        "--client.toolbarMode=minimal",
    ]
    return int(stcli.main() or 0)


if __name__ == "__main__":
    raise SystemExit(main())
