#!/usr/bin/env python3
"""Brand the Windows client as SanaDesk, pin its server, and apply supplied artwork."""
from __future__ import annotations

import base64
import io
import re
import sys
from pathlib import Path

from PIL import Image

REPO_URL = "https://github.com/nimaphotographer-eng/SanaDesk-Build"
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else None
if ROOT is None or not ROOT.is_dir():
    raise SystemExit("Usage: python apply_sanadesk_branding.py <source-directory>")

SCRIPT_ROOT = Path(__file__).resolve().parent.parent
ASSET_B64 = SCRIPT_ROOT / "branding-assets" / "SanaDesk-Icon-96.png.b64"

def read_text(rel: str) -> str:
    p = ROOT / rel
    if not p.is_file():
        raise SystemExit(f"ERROR: required source file missing: {rel}")
    return p.read_text(encoding="utf-8")

def write_text(rel: str, data: str) -> None:
    p = ROOT / rel
    p.write_text(data, encoding="utf-8", newline="")

def replace_exact(rel: str, old: str, new: str) -> None:
    data = read_text(rel)
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"ERROR: {rel}: expected one occurrence, found {count}: {old!r}")
    write_text(rel, data.replace(old, new, 1))

# The public endpoint and key are compiled into the product defaults by the earlier
# apply_sanadesk_defaults.py step. Never copy or package the private key.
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
        raise SystemExit(f"Missing SanaDesk server default: {required}")

if not ASSET_B64.is_file():
    raise SystemExit(f"Missing supplied SanaDesk logo payload: {ASSET_B64}")
try:
    png_bytes = base64.b64decode(ASSET_B64.read_text(encoding="ascii").strip(), validate=True)
    master = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
except Exception as exc:
    raise SystemExit(f"Invalid SanaDesk logo payload: {exc}")
if master.size != (96, 96):
    raise SystemExit(f"Expected 96x96 artwork source, got {master.size}")

def save_png(rel: str, size: int) -> None:
    target = ROOT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    master.resize((size, size), Image.Resampling.LANCZOS).save(target, optimize=True)

# Replace the visible application icon, tray icon, and Flutter header symbol.
for rel, size in (
    ("res/icon.png", 1024),
    ("flutter/assets/icon.png", 256),
    ("res/32x32.png", 32),
    ("res/64x64.png", 64),
    ("res/128x128.png", 128),
    ("res/128x128@2x.png", 256),
    ("flutter/assets/logo.png", 60),
    ("flutter/assets/logo_light.png", 60),
    ("flutter/assets/logo_dark.png", 60),
):
    save_png(rel, size)

ico_sizes = [(s, s) for s in (256, 128, 96, 64, 48, 40, 32, 24, 20, 16)]
for rel in ("res/icon.ico", "flutter/windows/runner/resources/app_icon.ico"):
    target = ROOT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    master.resize((256, 256), Image.Resampling.LANCZOS).save(target, format="ICO", sizes=ico_sizes)
tray = ROOT / "res/tray-icon.ico"
tray.parent.mkdir(parents=True, exist_ok=True)
master.resize((32, 32), Image.Resampling.LANCZOS).save(tray, format="ICO", sizes=[(32, 32)])

# SVG fallbacks and the Sciter header logo use the supplied symbol with no upstream artwork.
encoded = base64.b64encode(png_bytes).decode("ascii")
square_svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">'
    f'<image width="96" height="96" href="data:image/png;base64,{encoded}"/>'
    '</svg>'
)
header_svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="286.6" viewBox="0 0 349 100">'
    f'<image x="0" y="0" width="100" height="100" href="data:image/png;base64,{encoded}"/>'
    '<text x="116" y="68" font-family="Segoe UI, Arial, sans-serif" font-size="54" '
    'font-weight="600" fill="#202124">SanaDesk</text></svg>'
)
for rel in ("flutter/assets/icon.svg", "res/logo.svg"):
    write_text(rel, square_svg)
write_text("res/logo-header.svg", header_svg)

# Replace only user-visible Flutter branding and website destinations.
for p in (ROOT / "flutter/lib").rglob("*.dart"):
    data = p.read_text(encoding="utf-8")
    updated = data.replace("RustDesk", "SanaDesk")
    updated = re.sub(r"https://rustdesk\.com[^\s\"']*", REPO_URL, updated)
    updated = updated.replace("https://github.com/rustdesk/rustdesk/releases/tag/", REPO_URL + "/releases/tag/")
    updated = updated.replace("rustdesk://", "sanadesk://")
    updated = updated.replace("contains('rustdesk')", "contains('sanadesk')")
    if updated != data:
        p.write_text(updated, encoding="utf-8", newline="")

# Replace old app name in all translated strings; translation keys remain unchanged.
for p in (ROOT / "src/lang").rglob("*.rs"):
    data = p.read_text(encoding="utf-8")
    updated = data.replace("RustDesk", "SanaDesk")
    if updated != data:
        p.write_text(updated, encoding="utf-8", newline="")

# Sciter UI text, external links, and URI scheme (x86 / Windows 7 client).
for p in (ROOT / "src/ui").rglob("*.tis"):
    data = p.read_text(encoding="utf-8")
    updated = data.replace("RustDesk", "SanaDesk")
    updated = re.sub(r"https://rustdesk\.com[^\s\"']*", REPO_URL, updated)
    updated = updated.replace("rustdesk://", "sanadesk://")
    updated = updated.replace("url.indexOf('rustdesk')", "url.indexOf('sanadesk')")
    if updated != data:
        p.write_text(updated, encoding="utf-8", newline="")

# Hide the custom-server dialog completely in both supported Windows UIs.
replace_exact(
    "src/ui/index.tis",
    'const hide_server_settings = handler.get_builtin_option("hide-server-settings") == "Y";',
    "const hide_server_settings = true;",
)
replace_exact(
    "flutter/lib/desktop/pages/desktop_setting_page.dart",
    "    final hideServer =\n        bind.mainGetBuildinOption(key: kOptionHideServerSetting) == 'Y';",
    "    const hideServer = true;",
)

# Theme is a local appearance preference, not a server-enforced security policy.
replace_exact(
    "flutter/lib/desktop/pages/desktop_setting_page.dart",
    "    final isOptFixed = isOptionFixed(kCommConfKeyTheme);",
    "    const isOptFixed = false;",
)

# The Windows runner and Flutter FFI load the renamed native core library.
replace_exact("flutter/windows/CMakeLists.txt", "project(rustdesk LANGUAGES CXX)", "project(SanaDesk LANGUAGES CXX)")
replace_exact("flutter/windows/CMakeLists.txt", 'set(BINARY_NAME "rustdesk")', 'set(BINARY_NAME "SanaDesk")')
replace_exact(
    "flutter/windows/CMakeLists.txt",
    "COMPONENT Runtime RENAME librustdesk.dll)",
    "COMPONENT Runtime RENAME SanaDeskCore.dll)",
)
replace_exact("flutter/windows/runner/main.cpp", 'LoadLibraryA("librustdesk.dll")', 'LoadLibraryA("SanaDeskCore.dll")')
replace_exact("flutter/windows/runner/main.cpp", 'std::wstring app_name = L"RustDesk";', 'std::wstring app_name = L"SanaDesk";')
replace_exact(
    "flutter/lib/models/native_model.dart",
    "DynamicLibrary.open('librustdesk.dll')",
    "DynamicLibrary.open('SanaDeskCore.dll')",
)

# Windows metadata: file properties and Explorer description.
replace_exact("flutter/windows/runner/Runner.rc", 'VALUE "FileDescription", "RustDesk Remote Desktop" "\\\\0"', 'VALUE "FileDescription", "SanaDesk Remote Desktop" "\\\\0"')
replace_exact("flutter/windows/runner/Runner.rc", 'VALUE "InternalName", "rustdesk" "\\\\0"', 'VALUE "InternalName", "SanaDesk" "\\\\0"')
replace_exact("flutter/windows/runner/Runner.rc", 'VALUE "OriginalFilename", "rustdesk.exe" "\\\\0"', 'VALUE "OriginalFilename", "SanaDesk.exe" "\\\\0"')
replace_exact("flutter/windows/runner/Runner.rc", 'VALUE "ProductName", "RustDesk" "\\\\0"', 'VALUE "ProductName", "SanaDesk" "\\\\0"')

# Cargo metadata is displayed by Windows and bundle managers. Internal crate names
# are deliberately retained to avoid altering native build/import contracts.
cargo = read_text("Cargo.toml")
for old, new in (
    ('description = "RustDesk Remote Desktop"', 'description = "SanaDesk Remote Desktop"'),
    ('ProductName = "RustDesk"', 'ProductName = "SanaDesk"'),
    ('FileDescription = "RustDesk Remote Desktop"', 'FileDescription = "SanaDesk Remote Desktop"'),
    ('OriginalFilename = "rustdesk.exe"', 'OriginalFilename = "SanaDesk.exe"'),
    ('name = "RustDesk"', 'name = "SanaDesk"'),
    ('identifier = "com.carriez.rustdesk"', 'identifier = "com.sanadesk.app"'),
):
    cargo = cargo.replace(old, new)
write_text("Cargo.toml", cargo)

portable_cargo = read_text("libs/portable/Cargo.toml")
for old, new in (
    ('description = "RustDesk Remote Desktop"', 'description = "SanaDesk Remote Desktop"'),
    ('ProductName = "RustDesk"', 'ProductName = "SanaDesk"'),
    ('OriginalFilename = "rustdesk.exe"', 'OriginalFilename = "SanaDesk.exe"'),
    ('FileDescription = "RustDesk Remote Desktop"', 'FileDescription = "SanaDesk Remote Desktop"'),
):
    portable_cargo = portable_cargo.replace(old, new)
write_text("libs/portable/Cargo.toml", portable_cargo)

# Portable extractor uses an 8-byte package marker; "sanadesk" is also 8 bytes.
portable_main = read_text("libs/portable/src/main.rs")
portable_main = portable_main.replace('const APP_PREFIX: &str = "rustdesk";', 'const APP_PREFIX: &str = "sanadesk";')
portable_main = portable_main.replace('"rustdesk-verified-"', '"sanadesk-verified-"')
portable_main = portable_main.replace('"RUSTDESK_APPNAME"', '"SANADESK_APPNAME"')
portable_main = portable_main.replace("RuntimeBroker_rustdesk.exe", "RuntimeBroker_sanadesk.exe")
write_text("libs/portable/src/main.rs", portable_main)

portable_reader = read_text("libs/portable/src/bin_reader.rs")
portable_reader = portable_reader.replace('const IDENTIFIER: &[u8] = b"rustdesk";', 'const IDENTIFIER: &[u8] = b"sanadesk";')
write_text("libs/portable/src/bin_reader.rs", portable_reader)

portable_generator = read_text("libs/portable/generate.py")
portable_generator = portable_generator.replace('"rustdesk".encode(encoding=encoding)', '"sanadesk".encode(encoding=encoding)')
portable_generator = portable_generator.replace('default is rustdesk.exe', 'default is SanaDesk.exe')
portable_generator = portable_generator.replace("options.folder or './rustdesk'", "options.folder or './sanadesk'")
portable_generator = portable_generator.replace("options.executable = 'rustdesk.exe'", "options.executable = 'SanaDesk.exe'")
write_text("libs/portable/generate.py", portable_generator)

# Small assertions fail the CI early if any essential branding/server lock was missed.
checks = {
    "Flutter exe name": 'set(BINARY_NAME "SanaDesk")' in read_text("flutter/windows/CMakeLists.txt"),
    "Flutter native core": "SanaDeskCore.dll" in read_text("flutter/lib/models/native_model.dart"),
    "Server setting hidden": "const hideServer = true;" in read_text("flutter/lib/desktop/pages/desktop_setting_page.dart"),
    "Dark theme unlocked": "const isOptFixed = false;" in read_text("flutter/lib/desktop/pages/desktop_setting_page.dart"),
    "Sciter server menu hidden": "const hide_server_settings = true;" in read_text("src/ui/index.tis"),
    "Portable marker": 'b"sanadesk"' in read_text("libs/portable/src/bin_reader.rs"),
    "APP_NAME": 'RwLock::new("SanaDesk".to_owned())' in config,
}
if not all(checks.values()):
    raise SystemExit("Branding validation failed: " + repr(checks))
print("SUCCESS: SanaDesk UI, icons, app names, fixed server UI, and theme controls patched.")
