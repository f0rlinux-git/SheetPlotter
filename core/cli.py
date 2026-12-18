"""Cross-platform CLI launcher for SheetPlotter."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    """Launch the SheetPlotter Streamlit application."""
    app_path = Path(__file__).resolve().parent.parent / "app.py"
    if not app_path.exists():
        print(f"Error: Could not find Streamlit entrypoint at {app_path}", file=sys.stderr)
        return 1

    print("SheetPlotter \u2014 Created by f0rlinux-git (https://github.com/f0rlinux-git)")
    cmd = [sys.executable, "-m", "streamlit", "run", str(app_path), *sys.argv[1:]]
    result = subprocess.run(cmd, check=False)
    return int(result.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
