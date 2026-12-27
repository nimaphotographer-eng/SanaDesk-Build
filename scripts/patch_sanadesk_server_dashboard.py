#!/usr/bin/env python3
"""Extend the upstream RustDesk Server Tauri application with SanaDesk dashboard pages."""
from __future__ import annotations
import json
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("Usage: python patch_sanadesk_server_dashboard.py <server-source>")
root = Path(sys.argv[1]).resolve()

def put(rel: str, data: str) -> None:
    p = root / rel
    if not p.parent.is_dir():
        raise SystemExit(f"Missing upstream directory: {p.parent}")
    p.write_text(data, encoding="utf-8", newline="")

def read(rel: str) -> str:
    p = root / rel
    if not p.is_file():
        raise SystemExit(f"Missing upstream file: {p}")
    return p.read_text(encoding="utf-8-sig")

html = r'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SanaDesk Server</title>
  <link rel="icon" href="data:;base64,=">
  <script>addEventListener('contextmenu', e => e.preventDefault());</script>
  <script type="module" src="/main.js" defer></script>
</head>
<body>
  <div id="shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark">S</div>
        <div><div class="brand-name">SanaDesk</div><div class="brand-sub">SERVER CONTROL</div></div>
      </div>
      <div class="nav-caption">MANAGEMENT</div>
      <nav id="navigation">
        <button class="nav-item active" data-page="overview"><span class="nav-symbol">◫</span>Overview</button>
        <button class="nav-item" data-page="services"><span class="nav-symbol">⚙</span>Services</button>
        <button class="nav-item" data-page="network"><span class="nav-symbol">⌁</span>Network</button>
        <button class="nav-item" data-page="logs"><span class="nav-symbol">≡</span>Logs</button>
        <button class="nav-item" data-page="settings"><span class="nav-symbol">◇</span>Settings</button>
      </nav>
      <div class="sidebar-footer">
        <span class="footer-dot"></span>
        <span>Windows Server Manager</span>
      </div>
    </aside>

    <main class="main">
      <header class="topbar">
        <div>
          <div class="eyebrow">SANADESK / SERVER</div>
          <h1 id="page-title">Overview</h1>
        </div>
        <div class="topbar-right">
          <div class="refresh-meta"><span class="pulse"></span><span id="last-refresh">Checking server...</span></div>
          <button id="refresh-all" class="icon-button" title="Refresh status">↻</button>
        </div>
      </header>

      <section class="page active" id="page-overview">
        <div class="hero-row">
          <div class="hero-card">
            <div class="hero-copy">
              <div class="eyebrow light">SERVER HEALTH</div>
              <h2 id="overall-title">Checking services</h2>
              <p id="overall-subtitle">Reading Windows service state and network listeners.</p>
            </div>
            <div class="hero-state" id="overall-indicator"><span class="state-ring"></span><span id="overall-state">CHECKING</span></div>
          </div>
        </div>

        <div class="section-heading"><div><h2>Server services</h2><p>Live status of the SanaDesk ID and Relay processes.</p></div><button class="text-button" data-go="services">Manage services <span>→</span></button></div>
        <div class="service-cards">
          <article class="service-card">
            <div class="card-top"><div class="service-icon id-icon">ID</div><span class="status-pill unknown" id="id-status-pill">CHECKING</span></div>
            <h3>SanaDesk ID</h3><p class="card-description">Device registration and rendezvous service</p>
            <div class="service-meta"><span>Startup</span><strong id="id-startup">—</strong><span>Port</span><strong>TCP / UDP 9950</strong></div>
            <div class="card-actions"><button class="btn primary" data-service="SanaDesk-ID" data-action="start">Start</button><button class="btn secondary" data-service="SanaDesk-ID" data-action="restart">Restart</button></div>
          </article>
          <article class="service-card">
            <div class="card-top"><div class="service-icon relay-icon">RL</div><span class="status-pill unknown" id="relay-status-pill">CHECKING</span></div>
            <h3>SanaDesk Relay</h3><p class="card-description">Encrypted remote session relay service</p>
            <div class="service-meta"><span>Startup</span><strong id="relay-startup">—</strong><span>Port</span><strong>TCP 9951</strong></div>
            <div class="card-actions"><button class="btn primary" data-service="SanaDesk-Relay" data-action="start">Start</button><button class="btn secondary" data-service="SanaDesk-Relay" data-action="restart">Restart</button></div>
          </article>
        </div>

        <div class="section-heading compact"><div><h2>Network summary</h2><p>Configured ports currently listening on this computer.</p></div><button class="text-button" data-go="network">View network <span>→</span></button></div>
        <div class="metric-row">
          <div class="metric-card"><span class="metric-label">LISTENING PORTS</span><strong id="listening-count">—</strong><span class="metric-foot">of 6 configured</span></div>
          <div class="metric-card"><span class="metric-label">RELAY ENDPOINT</span><strong class="metric-endpoint" id="overview-relay-host">—</strong><span class="metric-foot">TCP 9951</span></div>
          <div class="metric-card"><span class="metric-label">AUTO START</span><strong id="automatic-count">—</strong><span class="metric-foot">services set to Automatic</span></div>
        </div>
        <div class="quick-actions">
          <div><h3>Quick actions</h3><p>Control both server processes together.</p></div>
          <div class="quick-buttons"><button class="btn primary" data-service="all" data-action="start">Start all</button><button class="btn secondary" data-service="all" data-action="restart">Restart all</button><button class="btn danger" data-service="all" data-action="stop">Stop all</button></div>
        </div>
      </section>

      <section class="page" id="page-services">
        <div class="page-intro"><h2>Windows services</h2><p>Install, repair, remove and control the SanaDesk background services.</p></div>
        <div class="service-list">
          <div class="service-row"><div class="service-row-main"><div class="service-icon id-icon">ID</div><div><h3>SanaDesk-ID</h3><p>Device registration and rendezvous · TCP/UDP 9950</p></div></div><span id="id-service-state" class="status-pill unknown">CHECKING</span><div class="service-row-meta"><span>Startup</span><strong id="id-service-startup">—</strong></div><div class="service-row-actions"><button class="btn small secondary" data-service="SanaDesk-ID" data-action="start">Start</button><button class="btn small secondary" data-service="SanaDesk-ID" data-action="stop">Stop</button><button class="btn small secondary" data-service="SanaDesk-ID" data-action="restart">Restart</button></div></div>
          <div class="service-row"><div class="service-row-main"><div class="service-icon relay-icon">RL</div><div><h3>SanaDesk-Relay</h3><p>Encrypted relay transport · TCP 9951</p></div></div><span id="relay-service-state" class="status-pill unknown">CHECKING</span><div class="service-row-meta"><span>Startup</span><strong id="relay-service-startup">—</strong></div><div class="service-row-actions"><button class="btn small secondary" data-service="SanaDesk-Relay" data-action="start">Start</button><button class="btn small secondary" data-service="SanaDesk-Relay" data-action="stop">Stop</button><button class="btn small secondary" data-service="SanaDesk-Relay" data-action="restart">Restart</button></div></div>
        </div>
        <div class="setup-card">
          <div><h3>Service installation</h3><p>Both services are configured for Automatic startup. ID depends on Relay and starts after it.</p><p class="muted-small">Repair recreates the SanaDesk service registrations. Executables, logs and keys are preserved.</p></div>
          <div class="setup-actions"><button class="btn primary" id="install-services">Install / Repair</button><button class="btn danger-outline" id="uninstall-services">Uninstall services</button></div>
        </div>
      </section>

      <section class="page" id="page-network">
        <div class="page-intro"><h2>Network and ports</h2><p>Live Windows listener checks. A port is shown as listening only when a local process has bound it.</p></div>
        <div class="table-wrap">
          <table><thead><tr><th>PROTOCOL</th><th>PORT</th><th>PURPOSE</th><th>STATUS</th><th>BOUND ADDRESS</th></tr></thead><tbody id="ports-body"><tr><td colspan="5" class="empty-row">Checking configured ports...</td></tr></tbody></table>
        </div>
        <div class="network-note"><span class="note-icon">i</span><div><strong>Network access is separate from local listening.</strong><p>This page verifies local listeners. Windows Firewall, router forwarding and external client reachability must be checked separately.</p></div></div>
        <button class="btn secondary" id="refresh-ports">Refresh ports</button>
      </section>

      <section class="page" id="page-logs">
        <div class="page-intro"><h2>Server logs</h2><p>Read the live output and error streams generated by each Windows service.</p></div>
        <div class="log-toolbar">
          <label>Service<select id="log-service"><option value="SanaDesk-ID">SanaDesk ID</option><option value="SanaDesk-Relay">SanaDesk Relay</option></select></label>
          <label>Log type<select id="log-kind"><option value="output">Normal output</option><option value="error">Error output</option></select></label>
          <label class="auto-scroll"><input id="auto-scroll" type="checkbox" checked> Auto-scroll</label>
          <button class="btn secondary" id="refresh-log">Refresh logs</button>
          <button class="btn secondary" id="open-log-folder">Open logs folder</button>
        </div>
        <textarea id="log-viewer" readonly spellcheck="false">Select a service to view logs.</textarea>
      </section>

      <section class="page" id="page-settings">
        <div class="page-intro"><h2>Server settings</h2><p>Configure the default Relay endpoint and inspect the server's public identity.</p></div>
        <div class="settings-card">
          <div class="settings-section">
            <div class="settings-title"><div><h3>Relay endpoint</h3><p>The host SanaDesk-ID advertises for clients to use as the relay server.</p></div><span class="settings-tag">TCP 9951</span></div>
            <label class="field-label" for="relay-host">Relay host (IP address or DNS name)</label>
            <div class="endpoint-input"><input id="relay-host" type="text" spellcheck="false" placeholder="192.168.20.36"><button class="btn primary" id="save-relay">Save endpoint</button></div>
            <p class="field-help">Saving updates the SanaDesk-ID service parameters and restarts ID when it is running. It does not change your key pair.</p>
          </div>
          <div class="settings-divider"></div>
          <div class="settings-section">
            <div class="settings-title"><div><h3>Public key</h3><p>Share this public key with SanaDesk clients when configuring your server.</p></div><span class="settings-tag">PUBLIC</span></div>
            <textarea id="public-key" readonly rows="2" spellcheck="false" placeholder="Public key file not found"></textarea>
            <p class="field-help">The private key is never displayed, copied into the package or regenerated by this manager.</p>
          </div>
          <div class="settings-divider"></div>
          <div class="settings-section">
            <div class="settings-title"><div><h3>Environment configuration</h3><p>Advanced settings stored in the root .env file.</p></div><span class="settings-tag">.ENV</span></div>
            <textarea id="env-config" rows="7" spellcheck="false"></textarea>
            <div class="env-actions"><p class="field-help">Saving writes .env and restarts running SanaDesk services.</p><button class="btn secondary" id="save-env">Save configuration</button></div>
          </div>
          <div class="settings-path"><span>SERVER DIRECTORY</span><strong id="server-directory">—</strong></div>
        </div>
      </section>

      <div id="toast" class="toast" role="status"></div>
    </main>
  </div>
</body>
</html>
'''
css = r'''@import url('data:text/css,');
:root {
  color-scheme: dark;
  --bg: #0c1422;
  --sidebar: #101c2d;
  --panel: #152338;
  --panel2: #1b2b42;
  --line: #2a3c54;
  --text: #e8eff8;
  --muted: #91a3ba;
  --dim: #6f839d;
  --teal: #18c6a3;
  --green: #39ce94;
  --yellow: #f0bc61;
  --red: #ef7180;
}
* { box-sizing: border-box; }
html, body { height: 100%; margin: 0; overflow: hidden; background: var(--bg); color: var(--text); font-family: "Segoe UI", Arial, sans-serif; }
button, input, select, textarea { font: inherit; }
button { cursor: pointer; }
#shell { height: 100vh; display: flex; min-width: 900px; }
.sidebar { width: 218px; flex: 0 0 218px; display: flex; flex-direction: column; background: var(--sidebar); border-right: 1px solid #203148; padding: 27px 15px 18px; }
.brand { display:flex; align-items:center; gap:12px; padding:0 10px 38px; }
.brand-mark { width:42px; height:42px; border-radius:12px; display:grid; place-items:center; background:linear-gradient(145deg,#20d2b0,#117c82); color:#061a22; font-size:25px; font-weight:800; box-shadow:0 8px 24px #0eab9633; }
.brand-name { font-size:18px; font-weight:700; letter-spacing:.2px; }
.brand-sub { margin-top:3px; color:var(--teal); font-size:9px; font-weight:800; letter-spacing:1.55px; }
.nav-caption,.eyebrow { color:var(--dim); font-size:9px; font-weight:800; letter-spacing:1.45px; }
.nav-caption { padding:0 12px 12px; }
#navigation { display:flex; flex-direction:column; gap:5px; }
.nav-item { height:43px; border:0; border-radius:8px; padding:0 13px; display:flex; align-items:center; gap:13px; color:var(--muted); background:transparent; text-align:left; font-size:13px; font-weight:600; transition:.15s ease; }
.nav-item:hover { background:#1a2a40; color:var(--text); }
.nav-item.active { background:#173949; color:#e7fffa; box-shadow:inset 3px 0 var(--teal); }
.nav-symbol { width:17px; text-align:center; font-size:17px; color:inherit; }
.sidebar-footer { margin-top:auto; padding:14px 10px 3px; border-top:1px solid #23344b; display:flex; align-items:center; gap:9px; color:var(--dim); font-size:10px; }
.footer-dot,.pulse { width:7px; height:7px; border-radius:50%; background:var(--green); box-shadow:0 0 0 4px #39ce941c; }
.main { flex:1; min-width:0; overflow:auto; padding:0 36px 36px; position:relative; }
.topbar { height:103px; display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #23344a; margin-bottom:28px; }
.topbar .eyebrow { color:var(--teal); }
h1 { font-size:25px; margin:5px 0 0; letter-spacing:-.4px; font-weight:650; }
.topbar-right { display:flex; align-items:center; gap:17px; }
.refresh-meta { display:flex; gap:9px; align-items:center; color:var(--muted); font-size:11px; }
.icon-button { border:1px solid var(--line); background:var(--panel); color:var(--text); width:35px; height:35px; border-radius:8px; font-size:23px; line-height:1; }
.icon-button:hover { border-color:var(--teal); color:var(--teal); }
.page { display:none; max-width:1250px; margin:0 auto; padding-bottom:35px; }
.page.active { display:block; }
.hero-card { border:1px solid #245065; border-radius:13px; min-height:139px; padding:25px 27px; background:linear-gradient(112deg,#123b4a 0%,#163248 48%,#17283d 100%); display:flex; justify-content:space-between; align-items:center; position:relative; overflow:hidden; }
.hero-card:after { content:""; position:absolute; width:290px; height:290px; border-radius:50%; right:105px; top:-195px; border:1px solid #ffffff0b; box-shadow:0 0 0 27px #ffffff05,0 0 0 56px #ffffff04; }
.eyebrow.light { color:#80e8d2; }
.hero-card h2 { font-size:24px; margin:9px 0 6px; font-weight:650; }
.hero-card p { margin:0; color:#a9c2d2; font-size:12px; }
.hero-state { position:relative; z-index:1; display:flex; align-items:center; gap:10px; font-size:10px; font-weight:800; letter-spacing:1.2px; color:#c8fff2; padding:10px 13px; border:1px solid #66d8bd44; border-radius:7px; background:#0b273b55; }
.state-ring { width:8px; height:8px; border-radius:50%; background:var(--green); box-shadow:0 0 0 5px #39ce9430; }
.section-heading { display:flex; align-items:center; justify-content:space-between; margin:28px 1px 14px; }
.section-heading h2,.page-intro h2 { font-size:16px; margin:0; font-weight:650; }
.section-heading p,.page-intro p { margin:5px 0 0; color:var(--muted); font-size:11px; }
.text-button { border:0; color:var(--teal); background:transparent; font-size:11px; font-weight:700; }
.text-button span { font-size:15px; padding-left:5px; }
.service-cards { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:15px; }
.service-card { border:1px solid var(--line); border-radius:11px; padding:18px 19px 16px; background:var(--panel); min-height:215px; }
.card-top { display:flex; justify-content:space-between; align-items:center; }
.service-icon { width:36px; height:36px; border-radius:9px; display:grid; place-items:center; font-size:11px; font-weight:900; letter-spacing:.3px; }
.id-icon { background:#164f5b; color:#60e5dc; }
.relay-icon { background:#45365d; color:#d5a9ff; }
.service-card h3 { margin:14px 0 4px; font-size:14px; }
.card-description { margin:0; color:var(--muted); font-size:10px; }
.service-meta { display:grid; grid-template-columns:65px 1fr 38px 1fr; gap:8px; align-items:center; margin-top:17px; font-size:10px; }
.service-meta span { color:var(--dim); }
.service-meta strong { color:#cbd7e5; font-weight:600; }
.card-actions { display:flex; gap:8px; margin-top:16px; }
.btn { border:1px solid transparent; height:34px; padding:0 15px; border-radius:7px; font-size:10px; font-weight:700; transition:.15s ease; white-space:nowrap; }
.btn.primary { background:var(--teal); color:#08232a; }
.btn.primary:hover { background:#36dfbd; }
.btn.secondary { background:#20334c; border-color:#344b67; color:#dce7f3; }
.btn.secondary:hover { border-color:#5a7996; background:#293e59; }
.btn.danger { background:#4a2737; color:#ffc5cc; border-color:#683347; }
.btn.danger:hover,.btn.danger-outline:hover { background:#633143; }
.btn.danger-outline { background:transparent; border-color:#754052; color:#ffb5c1; }
.btn.small { height:29px; padding:0 11px; font-size:9px; }
.status-pill { min-width:73px; text-align:center; padding:5px 8px; border-radius:20px; font-size:8px; font-weight:900; letter-spacing:.55px; border:1px solid transparent; }
.status-pill.running { color:#62e5af; background:#143e37; border-color:#286953; }
.status-pill.stopped { color:#f4c578; background:#493b25; border-color:#705833; }
.status-pill.missing { color:#ff9daa; background:#4a2935; border-color:#753d4c; }
.status-pill.unknown { color:#b0bfd0; background:#26364b; border-color:#3a4d64; }
.section-heading.compact { margin-top:26px; }
.metric-row { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:13px; }
.metric-card { background:#121f32; border:1px solid #263950; border-radius:9px; padding:15px 17px; min-height:92px; }
.metric-label { display:block; color:var(--dim); font-size:8px; font-weight:800; letter-spacing:1px; }
.metric-card strong { display:block; margin-top:8px; font-size:21px; font-weight:700; }
.metric-card strong.metric-endpoint { font-size:15px; overflow-wrap:anywhere; }
.metric-foot { display:block; color:var(--muted); margin-top:2px; font-size:9px; }
.quick-actions { display:flex; align-items:center; justify-content:space-between; gap:20px; background:var(--panel); border:1px solid var(--line); padding:16px 18px; border-radius:10px; margin-top:17px; }
.quick-actions h3 { font-size:12px; margin:0 0 4px; }
.quick-actions p { color:var(--muted); font-size:10px; margin:0; }
.quick-buttons { display:flex; gap:8px; flex-wrap:wrap; }
.page-intro { margin:2px 0 22px; }
.page-intro h2 { font-size:18px; }
.page-intro p { font-size:11px; }
.service-list { display:flex; flex-direction:column; gap:12px; }
.service-row { display:grid; grid-template-columns:minmax(210px,1.3fr) 90px 125px auto; align-items:center; gap:16px; background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:16px; }
.service-row-main { display:flex; align-items:center; gap:12px; min-width:0; }
.service-row-main h3 { margin:0 0 5px; font-size:12px; }
.service-row-main p { margin:0; color:var(--muted); font-size:9px; }
.service-row-meta { display:flex; flex-direction:column; gap:4px; font-size:9px; }
.service-row-meta span { color:var(--dim); }
.service-row-meta strong { color:#d2deeb; font-size:10px; }
.service-row-actions { display:flex; gap:6px; justify-content:flex-end; }
.setup-card { display:flex; align-items:center; justify-content:space-between; gap:24px; margin-top:20px; background:#172a3d; border:1px solid #304a63; border-radius:10px; padding:19px; }
.setup-card h3 { font-size:13px; margin:0 0 6px; }
.setup-card p { margin:0; color:#b2c2d2; font-size:10px; }
.setup-card p.muted-small { color:var(--dim); margin-top:7px; font-size:9px; }
.setup-actions { display:flex; gap:8px; }
.table-wrap { background:var(--panel); border:1px solid var(--line); border-radius:10px; overflow:hidden; }
table { width:100%; border-collapse:collapse; }
thead { background:#1c2d44; }
th { height:42px; color:var(--dim); font-size:8px; letter-spacing:.8px; text-align:left; padding:0 15px; }
td { height:48px; border-top:1px solid #263950; padding:0 15px; color:#cad7e5; font-size:10px; }
td .port-number { font-weight:800; font-size:11px; }
.port-protocol { display:inline-block; min-width:35px; padding:4px 6px; border-radius:5px; text-align:center; color:#9bd9e9; background:#203e51; font-size:8px; font-weight:800; }
.port-status { font-weight:900; font-size:8px; letter-spacing:.5px; }
.port-status.listening { color:var(--green); }
.port-status.offline { color:var(--yellow); }
.empty-row { text-align:center; color:var(--muted); height:85px; }
.network-note { display:flex; gap:11px; align-items:flex-start; margin:17px 0; padding:14px; border:1px solid #35445a; border-radius:8px; background:#172438; }
.note-icon { width:19px; height:19px; display:grid; place-items:center; flex:0 0 19px; border-radius:50%; background:#29425b; color:#9ec8e3; font-size:11px; font-weight:800; }
.network-note strong { font-size:10px; }
.network-note p { color:var(--muted); font-size:9px; margin:5px 0 0; }
.log-toolbar { display:flex; flex-wrap:wrap; align-items:end; gap:12px; margin-bottom:12px; }
.log-toolbar label { color:var(--muted); font-size:9px; display:flex; flex-direction:column; gap:6px; }
.log-toolbar select { min-width:145px; height:33px; border:1px solid #354b66; border-radius:6px; padding:0 10px; background:#18283d; color:var(--text); font-size:10px; }
.log-toolbar .auto-scroll { flex-direction:row; align-items:center; padding-bottom:8px; gap:7px; }
.log-toolbar input { accent-color:var(--teal); }
#log-viewer { width:100%; height:calc(100vh - 260px); min-height:300px; resize:vertical; border:1px solid var(--line); border-radius:9px; outline:0; padding:15px; background:#08111e; color:#a8ddcd; font:10px/1.5 Consolas, monospace; white-space:pre; }
.settings-card { background:var(--panel); border:1px solid var(--line); border-radius:10px; }
.settings-section { padding:21px; }
.settings-title { display:flex; align-items:flex-start; justify-content:space-between; gap:15px; margin-bottom:18px; }
.settings-title h3 { margin:0; font-size:13px; }
.settings-title p { margin:5px 0 0; color:var(--muted); font-size:10px; }
.settings-tag { border:1px solid #35516c; color:#9cb4cb; border-radius:15px; padding:4px 9px; font-size:8px; font-weight:800; letter-spacing:.6px; }
.field-label { display:block; color:#c7d5e4; font-size:9px; font-weight:700; margin-bottom:7px; }
.endpoint-input { display:flex; gap:9px; max-width:620px; }
input[type=text],#public-key,#env-config { border:1px solid #354b66; border-radius:6px; background:#0e1a2a; color:var(--text); outline:0; }
input[type=text] { height:37px; flex:1; padding:0 11px; font-size:11px; }
input:focus,textarea:focus { border-color:#26bda5 !important; box-shadow:0 0 0 2px #18c6a31c; }
.field-help { color:var(--dim); font-size:9px; margin:9px 0 0; }
.settings-divider { height:1px; background:#283a51; }
#public-key { width:100%; padding:11px; resize:none; color:#9ccfbe; font:10px Consolas,monospace; }
#env-config { width:100%; padding:12px; resize:vertical; min-height:130px; color:#c2d9d2; font:10px/1.5 Consolas,monospace; }
.env-actions { display:flex; align-items:center; justify-content:space-between; gap:12px; }
.env-actions .field-help { margin:0; }
.settings-path { padding:13px 21px; background:#101e30; border-radius:0 0 10px 10px; display:flex; flex-direction:column; gap:5px; }
.settings-path span { color:var(--dim); font-size:8px; letter-spacing:.8px; font-weight:800; }
.settings-path strong { color:#bfccd9; font-size:10px; font-weight:500; overflow-wrap:anywhere; }
.toast { position:fixed; right:32px; bottom:25px; padding:11px 15px; border-radius:8px; background:#203a4c; border:1px solid #3c6170; color:#dffbf3; font-size:10px; opacity:0; transform:translateY(12px); pointer-events:none; transition:.2s ease; box-shadow:0 10px 30px #0005; max-width:430px; z-index:10; }
.toast.show { opacity:1; transform:translateY(0); }
.toast.error { background:#482b37; border-color:#7b4656; color:#ffdbe1; }
@media(max-width:1050px) {
  .main { padding-left:22px; padding-right:22px; }
  .service-row { grid-template-columns:minmax(190px,1fr) 90px 100px; }
  .service-row-actions { grid-column:1/-1; justify-content:flex-start; padding-left:48px; }
}
'''
js = r'''const tauri = window.__TAURI__ && window.__TAURI__.tauri;
const eventApi = window.__TAURI__ && window.__TAURI__.event;
const invoke = tauri && tauri.invoke ? tauri.invoke : async () => { throw new Error('Tauri bridge is unavailable'); };

const state = {
  page: 'overview',
  dashboard: null,
  timer: null,
  toastTimer: null,
  busy: false
};

const $ = (id) => document.getElementById(id);
const pageTitles = {
  overview: 'Overview',
  services: 'Services',
  network: 'Network',
  logs: 'Logs',
  settings: 'Settings'
};

function toast(message, error = false) {
  const box = $('toast');
  box.textContent = message;
  box.className = 'toast show' + (error ? ' error' : '');
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => { box.className = 'toast'; }, 3400);
}

function showPage(page) {
  if (!pageTitles[page]) return;
  state.page = page;
  document.querySelectorAll('.page').forEach(el => el.classList.toggle('active', el.id === 'page-' + page));
  document.querySelectorAll('.nav-item').forEach(el => el.classList.toggle('active', el.dataset.page === page));
  $('page-title').textContent = pageTitles[page];
  if (page === 'logs') refreshLog();
  if (page === 'settings') fillSettings();
  if (page === 'network') renderPorts();
}

function serviceLabel(service) {
  const status = (service && service.status) || 'UNKNOWN';
  const pillClass = status === 'RUNNING' ? 'running' : status === 'NOT INSTALLED' ? 'missing' : status === 'STOPPED' ? 'stopped' : 'unknown';
  return { status, pillClass, startup: (service && service.startup) || '—' };
}

function setPill(el, service) {
  const info = serviceLabel(service);
  el.textContent = info.status;
  el.className = 'status-pill ' + info.pillClass;
}

function renderDashboard(data) {
  state.dashboard = data;
  const id = serviceLabel(data.id);
  const relay = serviceLabel(data.relay);
  const bothRunning = id.status === 'RUNNING' && relay.status === 'RUNNING';
  const bothMissing = id.status === 'NOT INSTALLED' && relay.status === 'NOT INSTALLED';
  $('overall-title').textContent = bothRunning ? 'SanaDesk is running' : bothMissing ? 'Services are not installed' : 'Server needs attention';
  $('overall-subtitle').textContent = bothRunning ? 'Both server processes are running as Windows services.' : 'At least one service is stopped, missing or needs attention.';
  $('overall-state').textContent = bothRunning ? 'ALL SYSTEMS OPERATIONAL' : bothMissing ? 'NOT INSTALLED' : 'CHECK SERVICES';
  $('overall-indicator').style.color = bothRunning ? '#c8fff2' : '#f5d28f';
  $('overall-indicator').querySelector('.state-ring').style.background = bothRunning ? 'var(--green)' : 'var(--yellow)';
  setPill($('id-status-pill'), data.id);
  setPill($('relay-status-pill'), data.relay);
  setPill($('id-service-state'), data.id);
  setPill($('relay-service-state'), data.relay);
  $('id-startup').textContent = id.startup;
  $('relay-startup').textContent = relay.startup;
  $('id-service-startup').textContent = id.startup;
  $('relay-service-startup').textContent = relay.startup;
  const ports = data.ports || [];
  const count = ports.filter(p => p.listening).length;
  $('listening-count').textContent = String(count);
  $('automatic-count').textContent = [id.startup, relay.startup].filter(x => x === 'Automatic').length + ' / 2';
  $('overview-relay-host').textContent = data.relay_host || '—';
  $('last-refresh').textContent = 'Updated ' + new Date().toLocaleTimeString();
  renderPorts();
  if (state.page === 'settings') fillSettings();
  if (state.page === 'logs') refreshLog();
}

function renderPorts() {
  const tbody = $('ports-body');
  if (!state.dashboard) return;
  const ports = state.dashboard.ports || [];
  if (!ports.length) {
    tbody.innerHTML = '<tr><td colspan="5" class="empty-row">No port data available.</td></tr>';
    return;
  }
  tbody.innerHTML = ports.map(p => {
    const status = p.listening ? 'LISTENING' : 'NOT LISTENING';
    const cls = p.listening ? 'listening' : 'offline';
    const bound = p.bound_address || '—';
    return '<tr><td><span class="port-protocol">' + escapeHtml(p.protocol) + '</span></td><td><span class="port-number">' + escapeHtml(String(p.port)) + '</span></td><td>' + escapeHtml(p.purpose) + '</td><td><span class="port-status ' + cls + '">' + status + '</span></td><td>' + escapeHtml(bound) + '</td></tr>';
  }).join('');
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
}

function fillSettings() {
  if (!state.dashboard) return;
  const host = state.dashboard.relay_host || '';
  if (document.activeElement !== $('relay-host')) $('relay-host').value = host;
  $('public-key').value = state.dashboard.public_key || 'Public key file not found in server directory.';
  if (document.activeElement !== $('env-config')) $('env-config').value = state.dashboard.env_text || '# SanaDesk server environment settings\nRUST_LOG=info\n';
  $('server-directory').textContent = state.dashboard.root || '—';
}

async function refreshDashboard(quiet = false) {
  try {
    const data = await invoke('get_server_dashboard');
    renderDashboard(data);
  } catch (error) {
    $('last-refresh').textContent = 'Status unavailable';
    if (!quiet) toast(String(error), true);
  }
}

async function serviceAction(service, action) {
  if (state.busy) return;
  state.busy = true;
  try {
    const response = await invoke('service_action', { service, action });
    toast(response || (action.charAt(0).toUpperCase() + action.slice(1)) + ' command completed.');
    await refreshDashboard(true);
  } catch (error) {
    toast(String(error), true);
    await refreshDashboard(true);
  } finally { state.busy = false; }
}

async function refreshLog() {
  if (state.page !== 'logs') return;
  const service = $('log-service').value;
  const kind = $('log-kind').value;
  try {
    const text = await invoke('get_service_log', { service, kind });
    const box = $('log-viewer');
    const shouldScroll = $('auto-scroll').checked;
    box.value = text || 'No log entries yet.';
    if (shouldScroll) box.scrollTop = box.scrollHeight;
  } catch (error) {
    $('log-viewer').value = 'Unable to read log: ' + String(error);
  }
}

async function saveRelay() {
  const host = $('relay-host').value.trim();
  if (!host) { toast('Enter a Relay IP address or DNS hostname.', true); return; }
  try {
    await invoke('save_relay_host', { host });
    toast('Relay endpoint saved. SanaDesk-ID has been updated.');
    await refreshDashboard(true);
  } catch (error) { toast(String(error), true); }
}

async function saveEnvironment() {
  try {
    await invoke('save_server_config', { content: $('env-config').value });
    toast('Environment configuration saved. Running services were restarted.');
    await refreshDashboard(true);
  } catch (error) { toast(String(error), true); }
}

document.querySelectorAll('.nav-item').forEach(button => button.addEventListener('click', () => showPage(button.dataset.page)));
document.querySelectorAll('[data-go]').forEach(button => button.addEventListener('click', () => showPage(button.dataset.go)));
document.querySelectorAll('[data-action][data-service]').forEach(button => {
  button.addEventListener('click', () => serviceAction(button.dataset.service, button.dataset.action));
});

$('refresh-all').addEventListener('click', () => refreshDashboard(false));
$('refresh-ports').addEventListener('click', () => refreshDashboard(false));
$('refresh-log').addEventListener('click', refreshLog);
$('log-service').addEventListener('change', refreshLog);
$('log-kind').addEventListener('change', refreshLog);
$('install-services').addEventListener('click', () => {
  if (confirm('Install or repair SanaDesk-ID and SanaDesk-Relay as Automatic Windows services? Existing key files will be preserved.')) serviceAction('all', 'install');
});
$('uninstall-services').addEventListener('click', () => {
  if (confirm('Remove both SanaDesk Windows service registrations? Server files, logs and keys will be kept.')) serviceAction('all', 'uninstall');
});
$('save-relay').addEventListener('click', saveRelay);
$('save-env').addEventListener('click', saveEnvironment);
$('open-log-folder').addEventListener('click', async () => {
  try { await invoke('open_logs_folder'); } catch (error) { toast(String(error), true); }
});

if (eventApi && eventApi.listen) {
  eventApi.listen('__update__', (event) => {
    const payload = event.payload;
    if (Array.isArray(payload) && payload[0] === 'file') {
      const file = String(payload[1] || '');
      if (file === '.env') {
        showPage('settings');
      } else {
        const isRelay = file.indexOf('SanaDesk-Relay') === 0;
        $('log-service').value = isRelay ? 'SanaDesk-Relay' : 'SanaDesk-ID';
        $('log-kind').value = /\.err$/i.test(file) ? 'error' : 'output';
        showPage('logs');
      }
    }
  });
}

refreshDashboard(false);
state.timer = setInterval(() => refreshDashboard(true), 2500);
'''
desktop_rs = r'''use std::{
    fs,
    path::PathBuf,
    process::{exit, Command},
    time::{Duration, Instant},
};

use async_std::task::sleep;
use crossbeam_channel::{Receiver, Sender};
use serde::Serialize;
use tauri::{
    CustomMenuItem, Manager, Menu, MenuItem, Submenu, SystemTray, SystemTrayEvent, SystemTrayMenu,
    SystemTrayMenuItem, WindowEvent,
};

use crate::{
    path,
    usecase::{view::Event, DesktopServiceState},
    BUFFER,
};

#[derive(Serialize)]
struct ServiceSnapshot {
    name: String,
    status: String,
    startup: String,
}

#[derive(Serialize)]
struct PortSnapshot {
    protocol: String,
    port: u16,
    purpose: String,
    listening: bool,
    bound_address: String,
}

#[derive(Serialize)]
struct DashboardSnapshot {
    id: ServiceSnapshot,
    relay: ServiceSnapshot,
    ports: Vec<PortSnapshot>,
    relay_host: String,
    public_key: String,
    env_text: String,
    root: String,
}

fn root_path() -> PathBuf {
    path()
}

fn run_capture(program: &str, args: &[&str]) -> Result<String, String> {
    let output = Command::new(program)
        .args(args)
        .current_dir(root_path())
        .output()
        .map_err(|e| format!("Could not run {}: {}", program, e))?;
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    if !output.status.success() && stdout.trim().is_empty() {
        return Err(if stderr.trim().is_empty() {
            format!("{} returned exit code {:?}", program, output.status.code())
        } else {
            stderr.trim().to_owned()
        });
    }
    Ok(format!("{}{}", stdout, stderr))
}

fn nssm_path() -> PathBuf {
    root_path().join("service").join("nssm.exe")
}

fn run_nssm(args: &[String]) -> Result<String, String> {
    let exe = nssm_path();
    if !exe.is_file() {
        return Err(format!("NSSM not found: {}", exe.display()));
    }
    let output = Command::new(&exe)
        .args(args)
        .current_dir(root_path())
        .output()
        .map_err(|e| format!("Could not run NSSM: {}", e))?;
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    if !output.status.success() {
        return Err(format!("NSSM failed: {} {}", stderr.trim(), stdout.trim()).trim().to_owned());
    }
    Ok(format!("{}{}", stdout, stderr).trim().to_owned())
}

fn service_exists(name: &str) -> bool {
    run_capture("sc.exe", &["query", name])
        .map(|s| s.to_uppercase().contains("SERVICE_NAME"))
        .unwrap_or(false)
}

fn service_status(name: &str) -> String {
    if !service_exists(name) {
        return "NOT INSTALLED".to_owned();
    }
    match run_capture("sc.exe", &["query", name]) {
        Ok(out) if out.to_uppercase().contains("RUNNING") => "RUNNING".to_owned(),
        Ok(out) if out.to_uppercase().contains("STOPPED") => "STOPPED".to_owned(),
        Ok(out) if out.to_uppercase().contains("START_PENDING") => "START PENDING".to_owned(),
        Ok(out) if out.to_uppercase().contains("STOP_PENDING") => "STOP PENDING".to_owned(),
        Ok(_) => "UNKNOWN".to_owned(),
        Err(_) => "UNKNOWN".to_owned(),
    }
}

fn service_startup(name: &str) -> String {
    if !service_exists(name) {
        return "—".to_owned();
    }
    match run_capture("sc.exe", &["qc", name]) {
        Ok(out) if out.to_uppercase().contains("AUTO_START") => "Automatic".to_owned(),
        Ok(out) if out.to_uppercase().contains("DEMAND_START") => "Manual".to_owned(),
        Ok(out) if out.to_uppercase().contains("DISABLED") => "Disabled".to_owned(),
        _ => "Unknown".to_owned(),
    }
}

fn service_snapshot(name: &str) -> ServiceSnapshot {
    ServiceSnapshot {
        name: name.to_owned(),
        status: service_status(name),
        startup: service_startup(name),
    }
}

fn netstat_listeners(protocol: &str) -> Vec<(u16, String)> {
    let output = match run_capture("netstat.exe", &["-ano", "-p", protocol]) {
        Ok(v) => v,
        Err(_) => return Vec::new(),
    };
    let mut listeners = Vec::new();
    for line in output.lines() {
        let columns: Vec<&str> = line.split_whitespace().collect();
        if columns.len() < 3 || !columns[0].eq_ignore_ascii_case(protocol) {
            continue;
        }
        if protocol.eq_ignore_ascii_case("tcp")
            && (columns.len() < 4 || !columns[3].eq_ignore_ascii_case("LISTENING"))
        {
            continue;
        }
        let local = columns[1];
        let port_text = match local.rsplit(':').next() {
            Some(v) => v,
            None => continue,
        };
        let port = match port_text.parse::<u16>() {
            Ok(v) => v,
            Err(_) => continue,
        };
        listeners.push((port, local.to_owned()));
    }
    listeners
}

fn port_snapshot(protocol: &str, port: u16, purpose: &str, listeners: &[(u16, String)]) -> PortSnapshot {
    let matched: Vec<String> = listeners
        .iter()
        .filter(|(p, _)| *p == port)
        .map(|(_, address)| address.clone())
        .collect();
    let mut unique = matched.clone();
    unique.sort();
    unique.dedup();
    PortSnapshot {
        protocol: protocol.to_owned(),
        port,
        purpose: purpose.to_owned(),
        listening: !unique.is_empty(),
        bound_address: if unique.is_empty() { "—".to_owned() } else { unique.join(", ") },
    }
}

fn relay_host() -> String {
    let args = vec![
        "get".to_owned(),
        "SanaDesk-ID".to_owned(),
        "AppParameters".to_owned(),
    ];
    let raw = run_nssm(&args).unwrap_or_default();
    let tokens: Vec<&str> = raw.split_whitespace().collect();
    for pair in tokens.windows(2) {
        if pair[0] == "-r" {
            return pair[1]
                .trim_matches('"')
                .strip_suffix(":9951")
                .unwrap_or(pair[1].trim_matches('"'))
                .to_owned();
        }
    }
    "192.168.20.36".to_owned()
}

#[tauri::command]
fn get_server_dashboard() -> DashboardSnapshot {
    let tcp = netstat_listeners("tcp");
    let udp = netstat_listeners("udp");
    let ports = vec![
        port_snapshot("TCP", 9950, "ID / rendezvous", &tcp),
        port_snapshot("UDP", 9950, "ID / rendezvous", &udp),
        port_snapshot("TCP", 9951, "Relay transport", &tcp),
        port_snapshot("TCP", 9952, "WebSocket ID", &tcp),
        port_snapshot("TCP", 9953, "WebSocket Relay", &tcp),
        port_snapshot("UDP", 9949, "NAT test", &udp),
    ];
    let root = root_path();
    let public_key = fs::read_to_string(root.join("id_ed25519.pub"))
        .unwrap_or_else(|_| String::new())
        .trim()
        .to_owned();
    let env_text = fs::read_to_string(root.join(".env"))
        .unwrap_or_else(|_| "# SanaDesk server environment settings\nRUST_LOG=info\n".to_owned());
    DashboardSnapshot {
        id: service_snapshot("SanaDesk-ID"),
        relay: service_snapshot("SanaDesk-Relay"),
        ports,
        relay_host: relay_host(),
        public_key,
        env_text,
        root: root.display().to_string(),
    }
}

fn run_service_script(name: &str) -> Result<String, String> {
    if name != "SanaDesk-ID" && name != "SanaDesk-Relay" {
        return Err("Invalid SanaDesk service name".to_owned());
    }
    let script = root_path().join("service").join("run.cmd");
    if !script.is_file() {
        return Err(format!("Service installer not found: {}", script.display()));
    }
    let output = Command::new("cmd.exe")
        .args(["/C", "service\\run.cmd", name])
        .current_dir(root_path())
        .output()
        .map_err(|e| format!("Could not run service installer: {}", e))?;
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    if !output.status.success() {
        return Err(format!("Service installation failed: {} {}", stdout.trim(), stderr.trim()));
    }
    Ok(format!("{}{}", stdout, stderr).trim().to_owned())
}

fn remove_service(name: &str) -> Result<(), String> {
    if !service_exists(name) {
        return Ok(());
    }
    let _ = run_nssm(&vec!["stop".to_owned(), name.to_owned()]);
    run_nssm(&vec!["remove".to_owned(), name.to_owned(), "confirm".to_owned()])?;
    Ok(())
}

fn install_services() -> Result<String, String> {
    let root = root_path();
    for required in [
        root.join("bin").join("SanaDesk-ID.exe"),
        root.join("bin").join("SanaDesk-Relay.exe"),
        root.join("service").join("nssm.exe"),
        root.join("id_ed25519"),
        root.join("id_ed25519.pub"),
    ] {
        if !required.is_file() {
            return Err(format!("Required server file is missing: {}", required.display()));
        }
    }
    fs::create_dir_all(root.join("logs")).map_err(|e| e.to_string())?;
    remove_service("SanaDesk-ID")?;
    remove_service("SanaDesk-Relay")?;
    run_service_script("SanaDesk-Relay")?;
    run_service_script("SanaDesk-ID")?;
    Ok("SanaDesk-Relay and SanaDesk-ID were installed as Automatic Windows services.".to_owned())
}

fn start_service(name: &str) -> Result<(), String> {
    if !service_exists(name) {
        return Err(format!("{} is not installed. Use Install / Repair first.", name));
    }
    run_nssm(&vec!["start".to_owned(), name.to_owned()])?;
    Ok(())
}

fn stop_service(name: &str) -> Result<(), String> {
    if !service_exists(name) {
        return Ok(());
    }
    run_nssm(&vec!["stop".to_owned(), name.to_owned()])?;
    Ok(())
}

fn restart_service(name: &str) -> Result<(), String> {
    if !service_exists(name) {
        return Err(format!("{} is not installed.", name));
    }
    if name == "SanaDesk-Relay" && service_status("SanaDesk-ID") == "RUNNING" {
        stop_service("SanaDesk-ID")?;
        run_nssm(&vec!["restart".to_owned(), name.to_owned()])?;
        start_service("SanaDesk-ID")?;
    } else {
        run_nssm(&vec!["restart".to_owned(), name.to_owned()])?;
    }
    Ok(())
}

fn start_all() -> Result<(), String> {
    start_service("SanaDesk-Relay")?;
    start_service("SanaDesk-ID")?;
    Ok(())
}

fn stop_all() -> Result<(), String> {
    stop_service("SanaDesk-ID")?;
    stop_service("SanaDesk-Relay")?;
    Ok(())
}

fn restart_all() -> Result<(), String> {
    stop_all()?;
    start_all()?;
    Ok(())
}

#[tauri::command]
fn service_action(service: String, action: String) -> Result<String, String> {
    match action.as_str() {
        "install" | "repair" if service == "all" => install_services(),
        "uninstall" if service == "all" => {
            remove_service("SanaDesk-ID")?;
            remove_service("SanaDesk-Relay")?;
            Ok("SanaDesk service registrations were removed. Keys and server files were kept.".to_owned())
        }
        "start" if service == "all" => { start_all()?; Ok("Both services started.".to_owned()) }
        "stop" if service == "all" => { stop_all()?; Ok("Both services stopped.".to_owned()) }
        "restart" if service == "all" => { restart_all()?; Ok("Both services restarted.".to_owned()) }
        "start" => { start_service(&service)?; Ok(format!("{} started.", service)) }
        "stop" => { stop_service(&service)?; Ok(format!("{} stopped.", service)) }
        "restart" => { restart_service(&service)?; Ok(format!("{} restarted.", service)) }
        _ => Err("Unsupported service action.".to_owned()),
    }
}

#[tauri::command]
fn save_relay_host(host: String) -> Result<String, String> {
    let host = host.trim();
    if host.is_empty()
        || host.len() > 253
        || !host.chars().all(|c| c.is_ascii_alphanumeric() || c == '.' || c == '-')
        || host.starts_with('.')
        || host.ends_with('.')
    {
        return Err("Enter a valid IPv4 address or DNS hostname.".to_owned());
    }
    if !service_exists("SanaDesk-ID") {
        return Err("SanaDesk-ID is not installed. Install the services first.".to_owned());
    }
    let args = vec![
        "set".to_owned(),
        "SanaDesk-ID".to_owned(),
        "AppParameters".to_owned(),
        format!("-p 9950 -r {}:9951", host),
    ];
    run_nssm(&args)?;
    if service_status("SanaDesk-ID") == "RUNNING" {
        restart_service("SanaDesk-ID")?;
    }
    Ok(format!("Relay endpoint saved: {}:9951", host))
}

#[tauri::command]
fn save_server_config(content: String) -> Result<String, String> {
    if content.len() > 128 * 1024 {
        return Err("The .env configuration is too large.".to_owned());
    }
    let root = root_path();
    fs::write(root.join(".env"), content).map_err(|e| format!("Could not save .env: {}", e))?;
    let id_running = service_status("SanaDesk-ID") == "RUNNING";
    let relay_running = service_status("SanaDesk-Relay") == "RUNNING";
    if relay_running && id_running {
        restart_all()?;
    } else if relay_running {
        restart_service("SanaDesk-Relay")?;
    } else if id_running {
        restart_service("SanaDesk-ID")?;
    }
    Ok("Environment configuration saved.".to_owned())
}

#[tauri::command]
fn get_service_log(service: String, kind: String) -> Result<String, String> {
    if service != "SanaDesk-ID" && service != "SanaDesk-Relay" {
        return Err("Invalid service name.".to_owned());
    }
    let extension = match kind.as_str() {
        "output" => "out",
        "error" => "err",
        _ => return Err("Invalid log type.".to_owned()),
    };
    let file = root_path().join("logs").join(format!("{}.{}", service, extension));
    if !file.is_file() {
        return Ok(format!("Log file not created yet: {}", file.display()));
    }
    let content = fs::read_to_string(&file).map_err(|e| format!("Could not read log: {}", e))?;
    let lines: Vec<&str> = content.lines().collect();
    let start = lines.len().saturating_sub(600);
    Ok(lines[start..].join("\n"))
}

#[tauri::command]
fn open_logs_folder() -> Result<(), String> {
    let folder = root_path().join("logs");
    fs::create_dir_all(&folder).map_err(|e| e.to_string())?;
    Command::new("explorer.exe")
        .arg(folder)
        .spawn()
        .map_err(|e| e.to_string())?;
    Ok(())
}

#[tauri::command]
fn root() -> String {
    root_path().to_str().unwrap_or_default().to_owned()
}

pub async fn run(sender: Sender<Event>, receiver: Receiver<Event>) {
    let setup_sender = sender.clone();
    let menu_sender = sender.clone();
    let tray_sender = sender.clone();
    let menu = Menu::new()
        .add_submenu(Submenu::new(
            "Service",
            Menu::new()
                .add_item(CustomMenuItem::new("restart", "Restart"))
                .add_native_item(MenuItem::Separator)
                .add_item(CustomMenuItem::new("start", "Start"))
                .add_item(CustomMenuItem::new("stop", "Stop")),
        ))
        .add_submenu(Submenu::new(
            "Logs",
            Menu::new()
                .add_item(CustomMenuItem::new("SanaDesk-ID.out", "SanaDesk-ID.out"))
                .add_item(CustomMenuItem::new("SanaDesk-ID.err", "SanaDesk-ID.err"))
                .add_native_item(MenuItem::Separator)
                .add_item(CustomMenuItem::new("SanaDesk-Relay.out", "SanaDesk-Relay.out"))
                .add_item(CustomMenuItem::new("SanaDesk-Relay.err", "SanaDesk-Relay.err")),
        ))
        .add_submenu(Submenu::new(
            "Configuration",
            Menu::new().add_item(CustomMenuItem::new(".env", ".env")),
        ));
    let tray = SystemTray::new().with_menu(
        SystemTrayMenu::new()
            .add_item(CustomMenuItem::new("restart", "Restart"))
            .add_native_item(SystemTrayMenuItem::Separator)
            .add_item(CustomMenuItem::new("start", "Start"))
            .add_item(CustomMenuItem::new("stop", "Stop"))
            .add_native_item(SystemTrayMenuItem::Separator)
            .add_item(CustomMenuItem::new("exit", "Exit GUI")),
    );
    let mut app = tauri::Builder::default()
        .on_window_event(|event| match event.event() {
            WindowEvent::CloseRequested { api, .. } => {
                api.prevent_close();
                event.window().minimize().unwrap();
                event.window().hide().unwrap();
            }
            _ => {}
        })
        .menu(menu)
        .on_menu_event(move |event| {
            menu_sender
                .send(Event::ViewAction(event.menu_item_id().to_owned()))
                .unwrap_or_default()
        })
        .system_tray(tray)
        .on_system_tray_event(move |app, event| match event {
            SystemTrayEvent::LeftClick { .. } => {
                let main = app.get_window("main").unwrap();
                if main.is_visible().unwrap() {
                    main.hide().unwrap();
                } else {
                    main.show().unwrap();
                    main.unminimize().unwrap();
                    main.set_focus().unwrap();
                }
            }
            SystemTrayEvent::MenuItemClick { id, .. } => {
                tray_sender.send(Event::ViewAction(id)).unwrap_or_default();
            }
            _ => {}
        })
        .setup(move |app| {
            setup_sender.send(Event::ViewInit).unwrap_or_default();
            app.listen_global("__action__", move |msg| {
                if msg.payload().unwrap_or_default() == r#""__init__""# {
                    setup_sender.send(Event::BrowserInit).unwrap_or_default();
                }
            });
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            root,
            get_server_dashboard,
            service_action,
            save_relay_host,
            save_server_config,
            get_service_log,
            open_logs_folder
        ])
        .build(tauri::generate_context!())
        .expect("error while running SanaDesk Server application");
    let mut now = Instant::now();
    let mut blink = false;
    let mut span = 0;
    let mut title = String::new();
    let product = "SanaDesk Server";
    let buffer = BUFFER.get().unwrap().to_owned();
    loop {
        for _ in 1..buffer {
            match receiver.recv_timeout(Duration::from_nanos(1)) {
                Ok(event) => {
                    let main = app.get_window("main").unwrap();
                    let menu = main.menu_handle();
                    let tray = app.tray_handle();
                    match event {
                        Event::BrowserUpdate((action, data)) if action.as_str() == "file" => {
                            let list = [
                                "SanaDesk-ID.out",
                                "SanaDesk-ID.err",
                                "SanaDesk-Relay.out",
                                "SanaDesk-Relay.err",
                                ".env",
                            ];
                            if list.contains(&data.as_str()) {
                                for file in list {
                                    menu.get_item(file)
                                        .set_selected(file == data)
                                        .unwrap_or_default();
                                }
                                app.emit_all("__update__", (action, data)).unwrap_or_default();
                            }
                        }
                        Event::ViewRenderAppExit => exit(0),
                        Event::ViewRenderServiceState(state) => {
                            let enabled = |id, enabled| {
                                menu.get_item(id).set_enabled(enabled).unwrap_or_default();
                                tray.get_item(id).set_enabled(enabled).unwrap_or_default();
                            };
                            title = format!("{} {:?}", product, state);
                            main.set_title(title.as_str()).unwrap_or_default();
                            match state {
                                DesktopServiceState::Started => {
                                    enabled("start", false);
                                    enabled("stop", true);
                                    enabled("restart", true);
                                    blink = false;
                                }
                                DesktopServiceState::Stopped => {
                                    enabled("start", true);
                                    enabled("stop", false);
                                    enabled("restart", false);
                                    blink = true;
                                }
                                _ => {
                                    enabled("start", false);
                                    enabled("stop", false);
                                    enabled("restart", false);
                                    blink = true;
                                }
                            }
                        }
                        _ => (),
                    }
                }
                Err(_) => break,
            }
        }
        let elapsed = now.elapsed().as_micros();
        if elapsed > 16666 {
            now = Instant::now();
            let iteration = app.run_iteration();
            if iteration.window_count == 0 {
                break;
            }
            if blink {
                if span > 1000000 {
                    span = 0;
                    app.get_window("main")
                        .unwrap()
                        .set_title(title.as_str())
                        .unwrap_or_default();
                } else {
                    span += elapsed;
                    if span > 500000 {
                        app.get_window("main")
                            .unwrap()
                            .set_title(product)
                            .unwrap_or_default();
                    }
                }
            }
        } else {
            sleep(Duration::from_micros(999)).await;
        }
    }
}
'''

# Replace the upstream Tauri webview with the enhanced SanaDesk version while
# retaining the official Tauri shell, system tray, and native Rust service layer.
put("ui/html/index.html", html)
put("ui/html/main.js", js)
put("ui/html/style.css", css)
put("ui/src/adapter/view/desktop.rs", desktop_rs)

# The Tauri UI still depends on the original code editor package only indirectly;
# keep its pinned package lock for reproducible npm install/build.
tauri_config = json.loads(read("ui/tauri.conf.json"))
tauri_config["package"]["productName"] = "SanaDesk Server"
tauri_config["tauri"]["windows"][0]["title"] = "SanaDesk Server"
put("ui/tauri.conf.json", json.dumps(tauri_config, indent=2, ensure_ascii=False) + "\n")

# Static contract checks ensure all requested pages and real invoke calls ship.
js_text = read("ui/html/main.js")
html_text = read("ui/html/index.html")
rust_text = read("ui/src/adapter/view/desktop.rs")
for label in ("Overview", "Services", "Network", "Logs", "Settings"):
    if label not in html_text:
        raise SystemExit(f"Missing requested UI page: {label}")
for command in (
    "get_server_dashboard", "service_action", "save_relay_host",
    "get_service_log", "save_server_config", "open_logs_folder",
):
    if command not in rust_text or command not in js_text:
        raise SystemExit(f"Missing wired Tauri command: {command}")
for port in ("9950", "9951", "9952", "9953", "9949"):
    if port not in rust_text:
        raise SystemExit(f"Missing server port contract: {port}")
if "id_ed25519" not in rust_text:
    raise SystemExit("Public-key reader was not included.")
print("SUCCESS: the official Tauri application now has Overview, Services, Network, Logs and Settings.")
print("Rust commands are wired for live service status/actions, listener checks, logs, Relay host and public-key/config reads.")
