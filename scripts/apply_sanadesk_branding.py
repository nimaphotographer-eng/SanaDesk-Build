#!/usr/bin/env python3
"""Apply SanaDesk branding, Windows runtime names, and supplied artwork to a pinned source tree."""
from __future__ import annotations

import base64
import io
import re
import shutil
import sys
from pathlib import Path

REPO_URL = "https://github.com/nimaphotographer-eng/SanaDesk-Build"
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else None
if ROOT is None or not ROOT.is_dir():
    raise SystemExit("Usage: python apply_sanadesk_branding.py <source-directory>")

SCRIPT_ROOT = Path(__file__).resolve().parent.parent
ASSET_B64 = SCRIPT_ROOT / "branding-assets" / "SanaDesk-Icon-256.png.b64"

def read_text(rel: str) -> str:
    p = ROOT / rel
    if not p.is_file():
        raise SystemExit(f"ERROR: required source file missing: {rel}")
    return p.read_text(encoding="utf-8")

def write_text(rel: str, data: str) -> None:
    p = ROOT / rel
    p.write_text(data, encoding="utf-8", newline="")

def replace_exact(rel: str, old: str, new: str, expected: int = 1) -> None:
    data = read_text(rel)
    count = data.count(old)
    if count != expected:
        raise SystemExit(f"ERROR: {rel}: expected {expected} occurrence(s), found {count} for {old!r}")
    write_text(rel, data.replace(old, new))

def replace_if_present(rel: str, old: str, new: str) -> None:
    data = read_text(rel)
    if old in data:
        write_text(rel, data.replace(old, new))

# Validate the server configuration already patched by apply_sanadesk_defaults.py.
config = read_text("libs/hbb_common/src/config.rs")
for required in (
    '"192.168.20.36:9950"',
    '"O6BC7iQktLTrYsCQlYx4l5AcDtYfl3gHrzFByjRDzC4="',
    "RENDEZVOUS_PORT: i32 = 9950",
    "RELAY_PORT: i32 = 9951",
    "WS_RENDEZVOUS_PORT: i32 = 9952",
    "WS_RELAY_PORT: i32 = 9953",
    'RwLock::new("SanaDesk".to_owned())',
):
    if required not in config:
        raise SystemExit(f"ERROR: expected SanaDesk server setting is missing: {required}")

# Read and validate the user's supplied artwork, kept in the build repository as base64 text.
if not ASSET_B64.is_file():
    raise SystemExit(f"ERROR: SanaDesk artwork payload is missing: {ASSET_B64}")
try:
    raw_png = base64.b64decode(ASSET_B64.read_text(encoding="ascii").strip(), validate=True)
except Exception as exc:
    raise SystemExit(f"ERROR: invalid base64 artwork payload: {exc}")
try:
    from PIL import Image
except ImportError as exc:
    raise SystemExit("ERROR: Pillow is required. Install with: python -m pip install Pillow==11.1.0") from exc

try:
    master = Image.open(io.BytesIO(raw_png)).convert("RGBA")
except Exception as exc:
    raise SystemExit(f"ERROR: supplied SanaDesk artwork is not a valid PNG: {exc}")
if master.size != (256, 256):
    raise SystemExit(f"ERROR: expected a 256x256 SanaDesk artwork source, got {master.size}")

def save_png(destination: str, size: int) -> None:
    target = ROOT / destination
    target.parent.mkdir(parents=True, exist_ok=True)
    master.resize((size, size), Image.Resampling.LANCZOS).save(target, optimize=True)

# Flutter and Sciter application artwork.
save_png("res/icon.png", 256)
save_png("flutter/assets/icon.png", 256)
save_png("res/32x32.png", 32)
save_png("res/64x64.png", 64)
save_png("res/128x128.png", 128)
save_png("res/128x128@2x.png", 256)
save_png("flutter/assets/logo.png", 60)
save_png("flutter/assets/logo_light.png", 60)
save_png("flutter/assets/logo_dark.png", 60)

ico_sizes = [(s, s) for s in (256, 128, 96, 64, 48, 40, 32, 24, 20, 16)]
for destination in (
    "res/icon.ico",
    "flutter/windows/runner/resources/app_icon.ico",
):
    target = ROOT / destination
    target.parent.mkdir(parents=True, exist_ok=True)
    master.save(target, format="ICO", sizes=ico_sizes)
tray = ROOT / "res/tray-icon.ico"
tray.parent.mkdir(parents=True, exist_ok=True)
master.resize((32, 32), Image.Resampling.LANCZOS).save(tray, format="ICO", sizes=[(32, 32)])

# Change product-facing localization text in every bundled language, but do not
# rename upstream Rust symbols, crate identifiers, or dependency repository URLs.
lang_files = list((ROOT / "src/lang").rglob("*.rs"))
if not lang_files:
    raise SystemExit("ERROR: source localization files were not found.")
for p in lang_files:
    data = p.read_text(encoding="utf-8")
    updated = data.replace("RustDesk", "SanaDesk")
    updated = updated.replace("https://rustdesk.com", REPO_URL)
    if updated != data:
        p.write_text(updated, encoding="utf-8", newline="")

# Sciter UI (the Windows 7-compatible x86 interface).
sciter_files = list((ROOT / "src/ui").rglob("*.tis"))
if not sciter_files:
    raise SystemExit("ERROR: Sciter UI sources were not found.")
for p in sciter_files:
    data = p.read_text(encoding="utf-8")
    updated = data.replace("RustDesk", "SanaDesk")
    updated = updated.replace("https://rustdesk.com", REPO_URL)
    updated = updated.replace("rustdesk://", "sanadesk://")
    updated = updated.replace("url.indexOf('rustdesk')", "url.indexOf('sanadesk')")
    if updated != data:
        p.write_text(updated, encoding="utf-8", newline="")

# Flutter desktop UI: update visible product labels, web destinations, and URI scheme.
flutter_ui_files = [
    "flutter/lib/common.dart",
    "flutter/lib/desktop/pages/desktop_home_page.dart",
    "flutter/lib/desktop/pages/desktop_setting_page.dart",
    "flutter/lib/desktop/pages/connection_page.dart",
    "flutter/lib/desktop/pages/install_page.dart",
    "flutter/lib/desktop/widgets/tabbar_widget.dart",
]
for rel in flutter_ui_files:
    data = read_text(rel)
    updated = data.replace("RustDesk", "SanaDesk")
    updated = updated.replace("https://rustdesk.com", REPO_URL)
    updated = updated.replace("https://github.com/rustdesk/rustdesk/releases/tag/", REPO_URL + "/releases/tag/")
    updated = updated.replace("rustdesk://", "sanadesk://")
    updated = updated.replace("contains('rustdesk')", "contains('sanadesk')")
    if updated != data:
        write_text(rel, updated)

# The app's URI scheme is derived from APP_NAME in the core. Keep the environment
# variable shared by the Windows runner and portable bootstrap consistently branded.
replace_if_present("flutter/lib/consts.dart", '"RUSTDESK_APPNAME"', '"SANADESK_APPNAME"')
replace_if_present("src/common.rs", '"RUSTDESK_APPNAME"', '"SANADESK_APPNAME"')
replace_if_present("libs/portable/src/main.rs", '"RUSTDESK_APPNAME"', '"SANADESK_APPNAME"')
replace_if_present("src/common.rs", '.eq("RustDesk")', '.eq("SanaDesk")')

# Windows Flutter runner loads the renamed native core library and uses SanaDesk
# as the fallback top-level window name.
replace_exact(
    "flutter/windows/CMakeLists.txt",
    "project(rustdesk LANGUAGES CXX)",
    "project(SanaDesk LANGUAGES CXX)",
)
replace_exact(
    "flutter/windows/CMakeLists.txt",
    'set(BINARY_NAME "rustdesk")',
    'set(BINARY_NAME "SanaDesk")',
)
replace_exact(
    "flutter/windows/CMakeLists.txt",
    "COMPONENT Runtime RENAME librustdesk.dll)",
    "COMPONENT Runtime RENAME SanaDeskCore.dll)",
)
replace_exact(
    "flutter/windows/runner/main.cpp",
    'LoadLibraryA("librustdesk.dll")',
    'LoadLibraryA("SanaDeskCore.dll")',
)
replace_exact(
    "flutter/windows/runner/main.cpp",
    'std::wstring app_name = L"RustDesk";',
    'std::wstring app_name = L"SanaDesk";',
)
replace_exact(
    "flutter/lib/models/native_model.dart",
    "DynamicLibrary.open('librustdesk.dll')",
    "DynamicLibrary.open('SanaDeskCore.dll')",
)

# Windows Explorer metadata and bundle metadata. Cargo package/crate names remain
# internal build identifiers; the produced Windows application is branded SanaDesk.
replace_exact("flutter/windows/runner/Runner.rc", 'VALUE "FileDescription", "RustDesk Remote Desktop" "\\0"', 'VALUE "FileDescription", "SanaDesk Remote Desktop" "\\0"')
replace_exact("flutter/windows/runner/Runner.rc", 'VALUE "InternalName", "rustdesk" "\\0"', 'VALUE "InternalName", "SanaDesk" "\\0"')
replace_exact("flutter/windows/runner/Runner.rc", 'VALUE "OriginalFilename", "rustdesk.exe" "\\0"', 'VALUE "OriginalFilename", "SanaDesk.exe" "\\0"')
replace_exact("flutter/windows/runner/Runner.rc", 'VALUE "ProductName", "RustDesk" "\\0"', 'VALUE "ProductName", "SanaDesk" "\\0"')

root_cargo = read_text("Cargo.toml")
root_cargo = root_cargo.replace('description = "RustDesk Remote Desktop"', 'description = "SanaDesk Remote Desktop"')
root_cargo = root_cargo.replace('ProductName = "RustDesk"', 'ProductName = "SanaDesk"')
root_cargo = root_cargo.replace('FileDescription = "RustDesk Remote Desktop"', 'FileDescription = "SanaDesk Remote Desktop"')
root_cargo = root_cargo.replace('OriginalFilename = "rustdesk.exe"', 'OriginalFilename = "SanaDesk.exe"')
root_cargo = root_cargo.replace('name = "RustDesk"', 'name = "SanaDesk"')
root_cargo = root_cargo.replace('identifier = "com.carriez.rustdesk"', 'identifier = "com.sanadesk.app"')
write_text("Cargo.toml", root_cargo)

portable_cargo = read_text("libs/portable/Cargo.toml")
portable_cargo = portable_cargo.replace('description = "RustDesk Remote Desktop"', 'description = "SanaDesk Remote Desktop"')
portable_cargo = portable_cargo.replace('ProductName = "RustDesk"', 'ProductName = "SanaDesk"')
portable_cargo = portable_cargo.replace('OriginalFilename = "rustdesk.exe"', 'OriginalFilename = "SanaDesk.exe"')
portable_cargo = portable_cargo.replace('FileDescription = "RustDesk Remote Desktop"', 'FileDescription = "SanaDesk Remote Desktop"')
write_text("libs/portable/Cargo.toml", portable_cargo)

# Portable self-extractor format uses an 8-byte application marker. The replacement
# is also eight bytes, so it remains format-compatible within this SanaDesk build.
portable_main = read_text("libs/portable/src/main.rs")
portable_main = portable_main.replace('"rustdesk"', '"sanadesk"')
portable_main = portable_main.replace('"rustdesk-verified-"', '"sanadesk-verified-"')
portable_main = portable_main.replace("RuntimeBroker_rustdesk.exe", "RuntimeBroker_sanadesk.exe")
portable_main = portable_main.replace("RustDesk's", "SanaDesk's")
write_text("libs/portable/src/main.rs", portable_main)

portable_reader = read_text("libs/portable/src/bin_reader.rs")
portable_reader = portable_reader.replace('b"rustdesk"', 'b"sanadesk"')
portable_reader = portable_reader.replace("rustdesk.exe", "SanaDesk.exe")
write_text("libs/portable/src/bin_reader.rs", portable_reader)

portable_generator = read_text("libs/portable/generate.py")
portable_generator = portable_generator.replace('"rustdesk"', '"sanadesk"')
portable_generator = portable_generator.replace("rustdesk.exe", "SanaDesk.exe")
portable_generator = portable_generator.replace("rustdesk-portable-packer", "sanadesk-portable-packer")
write_text("libs/portable/generate.py", portable_generator)

# Keep the old binary build crate name internal, but never stage the old binary names
# or old application marker in the deliverable folder/archive.
if 'ProductName = "SanaDesk"' not in read_text("Cargo.toml"):
    raise SystemExit("ERROR: Windows core metadata did not switch to SanaDesk.")
if 'FileDescription = "SanaDesk Remote Desktop"' not in read_text("Cargo.toml"):
    raise SystemExit("ERROR: Windows core description did not switch to SanaDesk.")
if 'set(BINARY_NAME "SanaDesk")' not in read_text("flutter/windows/CMakeLists.txt"):
    raise SystemExit("ERROR: Flutter Windows executable name did not switch to SanaDesk.")
if 'DynamicLibrary.open(\'SanaDeskCore.dll\')' not in read_text("flutter/lib/models/native_model.dart"):
    raise SystemExit("ERROR: Flutter native core loader was not renamed.")
if b"sanadesk" not in portable_reader.encode("utf-8"):
    raise SystemExit("ERROR: portable extractor marker was not renamed.")

print("SUCCESS: SanaDesk brand text, server defaults, artwork, Windows names, and portable marker applied.")
