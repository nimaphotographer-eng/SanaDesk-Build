#!/usr/bin/env python3
"""Apply SanaDesk's server and branding defaults to the pinned RustDesk source."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: python apply_sanadesk_defaults.py <rustdesk-source-directory>")
root = Path(sys.argv[1]).resolve()

changes = [
    (
        Path("libs/hbb_common/src/config.rs"),
        'pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];',
        'pub const RENDEZVOUS_SERVERS: &[&str] = &["192.168.20.36:9950"];',
    ),
    (
        Path("libs/hbb_common/src/config.rs"),
        'pub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";',
        'pub const RS_PUB_KEY: &str = "O6BC7iQktLTrYsCQlYx4l5AcDtYfl3gHrzFByjRDzC4=";',
    ),
    (Path("libs/hbb_common/src/config.rs"), "pub const RENDEZVOUS_PORT: i32 = 21116;", "pub const RENDEZVOUS_PORT: i32 = 9950;"),
    (Path("libs/hbb_common/src/config.rs"), "pub const RELAY_PORT: i32 = 21117;", "pub const RELAY_PORT: i32 = 9951;"),
    (Path("libs/hbb_common/src/config.rs"), "pub const WS_RENDEZVOUS_PORT: i32 = 21118;", "pub const WS_RENDEZVOUS_PORT: i32 = 9952;"),
    (Path("libs/hbb_common/src/config.rs"), "pub const WS_RELAY_PORT: i32 = 21119;", "pub const WS_RELAY_PORT: i32 = 9953;"),
    (
        Path("libs/hbb_common/src/config.rs"),
        'pub static ref APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
        'pub static ref APP_NAME: RwLock<String> = RwLock::new("SanaDesk".to_owned());',
    ),
    (Path("flutter/windows/runner/Runner.rc"), 'VALUE "FileDescription", "RustDesk Remote Desktop" "\\0"', 'VALUE "FileDescription", "SanaDesk Remote Desktop" "\\0"'),
    (Path("flutter/windows/runner/Runner.rc"), 'VALUE "ProductName", "RustDesk" "\\0"', 'VALUE "ProductName", "SanaDesk" "\\0"'),
    (Path("Cargo.toml"), 'ProductName = "RustDesk"', 'ProductName = "SanaDesk"'),
    (Path("Cargo.toml"), 'FileDescription = "RustDesk Remote Desktop"', 'FileDescription = "SanaDesk Remote Desktop"'),
    (Path("libs/portable/Cargo.toml"), 'description = "RustDesk Remote Desktop"', 'description = "SanaDesk Remote Desktop"'),
    (Path("libs/portable/Cargo.toml"), 'ProductName = "RustDesk"', 'ProductName = "SanaDesk"'),
    (Path("libs/portable/Cargo.toml"), 'FileDescription = "RustDesk Remote Desktop"', 'FileDescription = "SanaDesk Remote Desktop"'),
]

for rel, old, new in changes:
    path = root / rel
    if not path.is_file():
        raise SystemExit(f"ERROR: required source file not found: {path}")
    data = path.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"ERROR: expected exactly one match in {rel}, found {count}: {old}")
    path.write_text(data.replace(old, new, 1), encoding="utf-8", newline="")
    print(f"PATCHED: {rel}")

# Guard against silently leaving the upstream defaults in the relevant files.
config = (root / "libs/hbb_common/src/config.rs").read_text(encoding="utf-8")
required = [
    '"192.168.20.36:9950"',
    '"O6BC7iQktLTrYsCQlYx4l5AcDtYfl3gHrzFByjRDzC4="',
    "RENDEZVOUS_PORT: i32 = 9950",
    "RELAY_PORT: i32 = 9951",
    "WS_RENDEZVOUS_PORT: i32 = 9952",
    "WS_RELAY_PORT: i32 = 9953",
    'RwLock::new("SanaDesk".to_owned())',
]
missing = [item for item in required if item not in config]
if missing:
    raise SystemExit("ERROR: post-patch validation failed: " + "; ".join(missing))
root_cargo = (root / "Cargo.toml").read_text(encoding="utf-8")
if 'ProductName = "SanaDesk"' not in root_cargo or 'FileDescription = "SanaDesk Remote Desktop"' not in root_cargo:
    raise SystemExit("ERROR: root RustDesk executable branding was not applied.")
print("SUCCESS: SanaDesk server, key, ports and product defaults verified.")
