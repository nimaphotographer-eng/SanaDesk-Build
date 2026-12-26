SanaDesk Server Manager - Windows x64
======================================

This is a graphical Windows Forms application for managing the SanaDesk ID
and Relay Windows services. It is an administration tool; the server binaries
continue running as Windows services when this application is closed.

Requirements
------------
- Windows 10 / Windows Server 2019 or later recommended.
- .NET Framework 4.8.
- Run the manager with Administrator approval (UAC).

Installation
------------
1. Extract the manager package.
2. Copy SanaDesk-Server-Manager.exe and SanaDesk-Icon.png into the same
   permanent server directory that contains:
     SanaDesk-ID.exe
     SanaDesk-Relay.exe
     nssm.exe
     id_ed25519
     id_ed25519.pub
3. Keep the existing private/public key pair. Do not generate or replace keys.
4. Run SanaDesk-Server-Manager.exe and approve the UAC prompt.

The Services page can install/repair or uninstall both services. Installation
requires the existing key pair and server executables. Both services are set
to Automatic; ID depends on Relay; NSSM is configured to restart a server
process after an unexpected exit. Uninstall removes only service registrations.
It does not delete executables, logs or key files.

Pages
-----
Overview: ID/Relay status and start/stop/restart controls.
Services: install, repair and remove the Windows service registrations.
Network: live TCP/UDP listener checks for the configured SanaDesk ports.
Logs: displays the last 250 lines from each service's output and error logs.
Settings: displays the Relay host, applies endpoint changes to the ID service,
and displays the public key. The private key is never displayed.

Default endpoint
----------------
The initial Relay host is 192.168.20.36, TCP port 9951. On the Settings page,
you can change the host. A later production address can be configured without
regenerating the server key pair.

Important
---------
The manager does not configure Windows Firewall automatically. Required inbound
firewall ports for this build are TCP 9950, TCP 9951, TCP 9952, TCP 9953,
UDP 9950 and UDP 9949. Verify these against your deployment/network policy.

The manager controls local Windows services. It does not by itself prove that
remote clients can connect through your router/firewall or the public Internet.
