#!/usr/bin/env python3
"""Generate the upstream Tauri Windows icon set from the SanaDesk master PNG."""
from __future__ import annotations
import base64
import io
import sys
from pathlib import Path
from PIL import Image

if len(sys.argv) != 3:
    raise SystemExit("Usage: prepare_sanadesk_server_ui_icons.py <base64-icon> <ui-icons-dir>")

source = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
encoded = "".join(source.read_text(encoding="ascii").split())
image = Image.open(io.BytesIO(base64.b64decode(encoded, validate=True))).convert("RGBA")
if image.width != image.height or image.width < 128:
    raise SystemExit(f"Expected a square SanaDesk icon of at least 128px, got {image.size}")

sizes = {
    "32x32.png": 32,
    "128x128.png": 128,
    "128x128@2x.png": 256,
    "icon.png": 256,
    "Square30x30Logo.png": 30,
    "Square44x44Logo.png": 44,
    "Square71x71Logo.png": 71,
    "Square89x89Logo.png": 89,
    "Square107x107Logo.png": 107,
    "Square142x142Logo.png": 142,
    "Square150x150Logo.png": 150,
    "Square284x284Logo.png": 284,
    "Square310x310Logo.png": 310,
    "StoreLogo.png": 50,
}
for name, size in sizes.items():
    resized = image.resize((size, size), Image.Resampling.LANCZOS)
    resized.save(out / name, format="PNG", optimize=True)

ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
image.save(out / "icon.ico", format="ICO", sizes=ico_sizes)
print(f"Generated {len(sizes)} SanaDesk PNG icon assets and icon.ico from {source}.")
