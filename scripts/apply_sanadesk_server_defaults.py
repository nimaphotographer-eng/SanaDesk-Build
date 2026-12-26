#!/usr/bin/env python3
"""Patch the pinned Windows server source to SanaDesk's server identity and ports."""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("Usage: python apply_sanadesk_server_defaults.py <server-source-directory>")
root = Path(sys.argv[1]).resolve()
host = os.environ.get("SANADESK_SERVER_IP", "192.168.20.36").strip()
if not host or len(host) > 253 or not re.fullmatch(r"[A-Za-z0-9.-]+", host):
    raise SystemExit(f"Invalid SANADESK_SERVER_IP: {host!r}")
endpoint = f"{host}:9950"
public_key = "O6BC7iQktLTrYsCQlYx4l5AcDtYfl3gHrzFByjRDzC4="
config_path = root / "libs/hbb_common/src/config.rs"
if not config_path.is_file():
    raise SystemExit(f"Missing pinned server common configuration: {config_path}")
data = config_path.read_text(encoding="utf-8")

changes = (
    (
        'pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];',
        f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{endpoint}"];',
    ),
    (
        'pub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";',
        f'pub const RS_PUB_KEY: &str = "{public_key}";',
    ),
    ("pub const RENDEZVOUS_PORT: i32 = 21116;", "pub const RENDEZVOUS_PORT: i32 = 9950;"),
    ("pub const RELAY_PORT: i32 = 21117;", "pub const RELAY_PORT: i32 = 9951;"),
    ("pub const WS_RENDEZVOUS_PORT: i32 = 21118;", "pub const WS_RENDEZVOUS_PORT: i32 = 9952;"),
    ("pub const WS_RELAY_PORT: i32 = 21119;", "pub const WS_RELAY_PORT: i32 = 9953;"),
    (
        'pub static ref APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
        'pub static ref APP_NAME: RwLock<String> = RwLock::new("SanaDesk".to_owned());',
    ),
)
for old, new in changes:
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"Expected one matching server setting, found {count}: {old}")
    data = data.replace(old, new, 1)
config_path.write_text(data, encoding="utf-8", newline="")

for required in (
    f'"{endpoint}"',
    f'"{public_key}"',
    "RENDEZVOUS_PORT: i32 = 9950",
    "RELAY_PORT: i32 = 9951",
    "WS_RENDEZVOUS_PORT: i32 = 9952",
    "WS_RELAY_PORT: i32 = 9953",
    'RwLock::new("SanaDesk".to_owned())',
):
    if required not in data:
        raise SystemExit(f"Post-patch verification failed: {required}")

print(f"SUCCESS: SanaDesk server defaults verified for {endpoint}; relay port=9951.")
print("No private key was copied, regenerated, or embedded.")
