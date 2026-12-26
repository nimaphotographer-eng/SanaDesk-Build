SanaDesk Server - Upstream Desktop UI (Windows x64)
===================================================

This package uses the original RustDesk Server Windows desktop UI source
(Tauri) from the exact server source revision pinned by this project, rebranded
for SanaDesk. It is not the separately-created WinForms manager.

Contents
--------
SanaDesk-Server.exe       Original upstream Tauri desktop server UI, rebranded
bin\SanaDesk-ID.exe       SanaDesk ID / rendezvous server
bin\SanaDesk-Relay.exe    SanaDesk relay server
service\nssm.exe          Pinned x64 NSSM Windows service wrapper
service\run.cmd           SanaDesk service registration script
logs\                     Service output/error logs
.env                      Server environment settings shown in the UI
SanaDesk-Icon.png         SanaDesk brand artwork
LICENSE                   Upstream server license

An existing root .env file is not included or overwritten by this package.

Install / upgrade in an existing SanaDesk server folder
--------------------------------------------------------
1. Back up the current id_ed25519 and id_ed25519.pub files.
2. Extract this ZIP into the existing permanent server folder (for example
   D:\Rust). Allow SanaDesk-Server.exe, the bin folder and service folder to
   be added/replaced. Do NOT overwrite or delete the current key files.
3. Run SanaDesk-Server.exe as Administrator.
4. For the first migration from an already-running SanaDesk package, choose
   Service > Stop once, then Service > Start. Stop removes the old service
   registrations; Start recreates SanaDesk-Relay first and SanaDesk-ID second
   using the new bin\ executables. Both services are configured for Automatic
   startup; ID depends on Relay.
5. The GUI can be closed to the system tray; the Windows services continue
   running independently.

The manager uses the same server root as its working directory. Keep the
existing id_ed25519 and id_ed25519.pub files in that root. The private key is
not included in this package and is never generated or replaced.

UI functions
------------
- Service menu and system tray: Start, Stop, Restart and Exit GUI.
- Logs menu: SanaDesk-ID.out/.err and SanaDesk-Relay.out/.err.
- Configuration menu: open and edit the root .env (Ctrl+S saves and restarts services). If it does not exist, the UI shows SanaDesk defaults and creates it only when you save.
- Auto-scroll for live logs.

Network
-------
ID / rendezvous: TCP+UDP 9950
Relay:             TCP 9951
WebSocket ID:      TCP 9952
WebSocket Relay:   TCP 9953
NAT test:          UDP 9949

The service binaries and ports are compiled/configured for test endpoint
192.168.20.36. A later production address requires a separate build or an
edited service launch argument. The public/private server key pair stays the
same unless you deliberately replace it.

Important
---------
- This package is Windows x64.
- The UI is the legacy upstream Tauri desktop server UI. The official RustDesk
  documentation marks the old Windows GUI path as no longer maintained. This
  SanaDesk package is rebuilt and adapted from the pinned upstream source.
- Tauri requires Microsoft Edge WebView2 Runtime. If the manager does not open,
  install the current Microsoft Edge WebView2 Runtime and launch again.
- Firewall rules are not modified by the portable package. Confirm that the
  required TCP/UDP ports above are allowed by Windows Firewall and the router.
- The manager controls local Windows services; it does not prove remote reachability.
- Server source is AGPL-3.0. Preserve LICENSE and corresponding modified source
  when distributing binaries.
