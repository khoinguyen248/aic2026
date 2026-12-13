"""Render the editorial diagram HTML files to 2x PNG with headless Microsoft Edge.

Usage: python render_editorial_png.py <out_dir> [name ...]
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIAGRAMS = HERE / "diagrams"
NAMES = ["09_component_architecture", "16_temporal_pipeline", "15_preprocessing_pipeline",
         "11_data_model", "10_deployment"]
EDGE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    names = sys.argv[2:] or NAMES
    edge = next((p for p in EDGE_CANDIDATES if p.exists()), None)
    if edge is None:
        print("Microsoft Edge not found")
        return 1
    for name in names:
        src = DIAGRAMS / f"{name}.html"
        m = re.search(r'viewBox="0 0 (\d+) (\d+)"', src.read_text(encoding="utf-8"))
        w, h = int(m.group(1)), int(m.group(2))
        png = out / f"{name}.png"
        subprocess.run([
            str(edge), "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--force-device-scale-factor=2", f"--window-size={w},{h}",
            f"--screenshot={png}", src.as_uri(),
        ], check=True, capture_output=True, timeout=60)
        print("wrote", png)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
