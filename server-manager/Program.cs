using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.NetworkInformation;
using System.ServiceProcess;
using System.Text;
using System.Text.RegularExpressions;
using System.Windows.Forms;

namespace SanaDesk.ServerManager
{
    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainForm());
        }
    }

    internal sealed class MainForm : Form
    {
        private static readonly Color Bg = Color.FromArgb(11, 18, 32);
        private static readonly Color HeaderBg = Color.FromArgb(16, 27, 45);
        private static readonly Color PanelBg = Color.FromArgb(19, 31, 51);
        private static readonly Color PanelAlt = Color.FromArgb(25, 40, 63);
        private static readonly Color Accent = Color.FromArgb(22, 198, 164);
        private static readonly Color TextMain = Color.FromArgb(232, 239, 248);
        private static readonly Color TextMuted = Color.FromArgb(143, 160, 181);
        private static readonly Color Good = Color.FromArgb(48, 205, 145);
        private static readonly Color Warn = Color.FromArgb(242, 184, 75);
        private static readonly Color Bad = Color.FromArgb(239, 99, 117);

        private readonly string root = Path.GetDirectoryName(Application.ExecutablePath);
        private readonly Dictionary<string, Panel> pages = new Dictionary<string, Panel>();
        private readonly Label idOverviewStatus = new Label();
        private readonly Label relayOverviewStatus = new Label();
        private readonly Label overallStatus = new Label();
        private readonly Label idServiceDetail = new Label();
        private readonly Label relayServiceDetail = new Label();
        private readonly DataGridView portsGrid = new DataGridView();
        private readonly TextBox logText = new TextBox();
        private readonly ComboBox logService = new ComboBox();
        private readonly TextBox endpointText = new TextBox();
        private readonly TextBox publicKeyText = new TextBox();
        private readonly Label installPathText = new Label();
        private readonly System.Windows.Forms.Timer refreshTimer = new System.Windows.Forms.Timer();
        private Panel pageHost;
        private bool refreshing;

        private const string IdService = "SanaDesk-ID";
        private const string RelayService = "SanaDesk-Relay";
        private const string DefaultHost = "192.168.20.36";

        public MainForm()
        {
            Text = "SanaDesk Server Manager";
            StartPosition = FormStartPosition.CenterScreen;
            MinimumSize = new Size(1000, 680);
            Size = new Size(1220, 800);
            BackColor = Bg;
            ForeColor = TextMain;
            Font = new Font("Segoe UI", 9F, FontStyle.Regular);

            BuildShell();
            BuildOverviewPage();
            BuildServicesPage();
            BuildNetworkPage();
            BuildLogsPage();
            BuildSettingsPage();
            ShowPage("Overview");

            refreshTimer.Interval = 2500;
            refreshTimer.Tick += delegate { RefreshAll(); };
            refreshTimer.Start();
            RefreshAll();
        }

        private void BuildShell()
        {
            var header = new Panel { Dock = DockStyle.Top, Height = 78, BackColor = HeaderBg };
            Controls.Add(header);

            var logo = new PictureBox
            {
                Location = new Point(22, 13),
                Size = new Size(50, 50),
                SizeMode = PictureBoxSizeMode.Zoom,
                BackColor = Color.Transparent
            };
            string logoPath = Path.Combine(root, "SanaDesk-Icon.png");
            if (File.Exists(logoPath))
            {
                try { logo.Image = new Bitmap(logoPath); }
                catch { }
            }
            header.Controls.Add(logo);
            header.Controls.Add(new Label
            {
                Text = "SanaDesk",
                Font = new Font("Segoe UI", 19F, FontStyle.Bold),
                ForeColor = TextMain,
                AutoSize = true,
                Location = new Point(82, 12)
            });
            header.Controls.Add(new Label
            {
                Text = "SERVER CONTROL CENTER",
                Font = new Font("Segoe UI", 8.5F, FontStyle.Bold),
                ForeColor = Accent,
                AutoSize = true,
                Location = new Point(84, 45)
            });

            overallStatus.Text = "Checking services...";
            overallStatus.AutoSize = true;
            overallStatus.Font = new Font("Segoe UI", 9F, FontStyle.Bold);
            overallStatus.ForeColor = Warn;
            header.Controls.Add(overallStatus);
            header.Resize += delegate
            {
                overallStatus.Location = new Point(header.ClientSize.Width - overallStatus.Width - 26, 30);
            };

            var nav = new Panel { Dock = DockStyle.Left, Width = 194, BackColor = Color.FromArgb(13, 23, 39) };
            Controls.Add(nav);
            var navTitle = new Label
            {
                Text = "MANAGEMENT",
                ForeColor = TextMuted,
                Font = new Font("Segoe UI", 8F, FontStyle.Bold),
                AutoSize = true,
                Location = new Point(22, 25)
            };
            nav.Controls.Add(navTitle);

            string[] items = { "Overview", "Services", "Network", "Logs", "Settings" };
            int y = 62;
            foreach (string item in items)
            {
                var button = new Button
                {
                    Text = "   " + item,
                    Tag = item,
                    Location = new Point(12, y),
                    Size = new Size(170, 43),
                    FlatStyle = FlatStyle.Flat,
                    BackColor = Color.FromArgb(13, 23, 39),
                    ForeColor = TextMuted,
                    TextAlign = ContentAlignment.MiddleLeft,
                    Font = new Font("Segoe UI", 9.5F, FontStyle.Bold),
                    Cursor = Cursors.Hand
                };
                button.FlatAppearance.BorderSize = 0;
                button.FlatAppearance.MouseOverBackColor = PanelAlt;
                button.Click += delegate(object sender, EventArgs e) { ShowPage((string)((Button)sender).Tag); };
                nav.Controls.Add(button);
                y += 49;
            }

            var bottom = new Label
            {
                Text = "SanaDesk Server\nWindows service manager",
                ForeColor = TextMuted,
                Font = new Font("Segoe UI", 8F),
                AutoSize = true,
                Location = new Point(22, nav.Height - 65),
                Anchor = AnchorStyles.Left | AnchorStyles.Bottom
            };
            nav.Controls.Add(bottom);
            nav.Resize += delegate { bottom.Location = new Point(22, nav.ClientSize.Height - 62); };

            pageHost = new Panel { Name = "pageHost", Dock = DockStyle.Fill, BackColor = Bg, Padding = new Padding(24) };
            Controls.Add(pageHost);
            pageHost.BringToFront();
            nav.BringToFront();
        }

        private void AddPage(string name, Panel page)
        {
            page.Dock = DockStyle.Fill;
            page.BackColor = Bg;
            page.Visible = false;
            pageHost.Controls.Add(page);
            pages[name] = page;
        }

        private void ShowPage(string name)
        {
            foreach (var pair in pages) pair.Value.Visible = pair.Key == name;
            if (name == "Logs") RefreshLogs();
            if (name == "Network") RefreshPorts();
        }

        private Label Heading(string title)
        {
            return new Label
            {
                Text = title,
                Font = new Font("Segoe UI", 20F, FontStyle.Bold),
                ForeColor = TextMain,
                AutoSize = true,
                Location = new Point(2, 0)
            };
        }

        private Label Subheading(string text, int x, int y)
        {
            return new Label { Text = text, Location = new Point(x, y), AutoSize = true, ForeColor = TextMuted, Font = new Font("Segoe UI", 9F) };
        }

        private void BuildOverviewPage()
        {
            var page = new Panel();
            AddPage("Overview", page);
            page.Controls.Add(Heading("Server overview"));
            page.Controls.Add(Subheading("Live status of the SanaDesk ID and Relay services.", 3, 42));

            var cards = new FlowLayoutPanel
            {
                Location = new Point(0, 82),
                Size = new Size(940, 224),
                FlowDirection = FlowDirection.LeftToRight,
                WrapContents = false,
                BackColor = Bg,
                Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right
            };
            page.Controls.Add(cards);
            cards.Controls.Add(BuildServiceCard("SanaDesk ID", "Device registration and rendezvous", IdService, idOverviewStatus));
            cards.Controls.Add(BuildServiceCard("SanaDesk Relay", "Encrypted relay transport", RelayService, relayOverviewStatus));

            var actionPanel = new Panel { Location = new Point(0, 330), Size = new Size(940, 118), BackColor = PanelBg, Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right };
            page.Controls.Add(actionPanel);
            actionPanel.Controls.Add(new Label { Text = "Quick actions", ForeColor = TextMain, Font = new Font("Segoe UI", 11F, FontStyle.Bold), AutoSize = true, Location = new Point(20, 17) });
            actionPanel.Controls.Add(MakeButton("Start all services", Accent, delegate { StartAllServices(); }, 20, 58, 170, 38));
            actionPanel.Controls.Add(MakeButton("Stop all services", Color.FromArgb(83, 54, 68), delegate { StopAllServices(); }, 202, 58, 160, 38));
            actionPanel.Controls.Add(MakeButton("Restart all", PanelAlt, delegate { RestartAllServices(); }, 374, 58, 130, 38));
            actionPanel.Controls.Add(MakeButton("Open server folder", PanelAlt, delegate { OpenRootFolder(); }, 516, 58, 170, 38));

            page.Controls.Add(Subheading("Services run independently in the background. Closing this manager does not stop the server.", 4, 478));
        }

        private Control BuildServiceCard(string title, string subtitle, string serviceName, Label statusLabel)
        {
            var card = new Panel { Size = new Size(445, 194), BackColor = PanelBg, Margin = new Padding(0, 0, 18, 0) };
            card.Controls.Add(new Label { Text = title, ForeColor = TextMain, Font = new Font("Segoe UI", 13F, FontStyle.Bold), AutoSize = true, Location = new Point(20, 17) });
            card.Controls.Add(new Label { Text = subtitle, ForeColor = TextMuted, Font = new Font("Segoe UI", 8.5F), AutoSize = true, Location = new Point(21, 47) });
            statusLabel.Text = "Checking...";
            statusLabel.ForeColor = Warn;
            statusLabel.Font = new Font("Segoe UI", 11F, FontStyle.Bold);
            statusLabel.AutoSize = true;
            statusLabel.Location = new Point(21, 88);
            card.Controls.Add(statusLabel);
            card.Controls.Add(MakeButton("Start", Accent, delegate { ChangeService(serviceName, true); }, 20, 137, 92, 36));
            card.Controls.Add(MakeButton("Stop", Color.FromArgb(83, 54, 68), delegate { ChangeService(serviceName, false); }, 122, 137, 82, 36));
            card.Controls.Add(MakeButton("Restart", PanelAlt, delegate { RestartService(serviceName); }, 214, 137, 96, 36));
            return card;
        }

        private void BuildServicesPage()
        {
            var page = new Panel();
            AddPage("Services", page);
            page.Controls.Add(Heading("Windows services"));
            page.Controls.Add(Subheading("Install, remove and control the two background server processes.", 3, 42));

            var info = new Panel { Location = new Point(0, 82), Size = new Size(900, 118), BackColor = PanelBg };
            page.Controls.Add(info);
            info.Controls.Add(new Label { Text = "SanaDesk-ID", ForeColor = TextMain, Font = new Font("Segoe UI", 12F, FontStyle.Bold), Location = new Point(20, 18), AutoSize = true });
            idServiceDetail.Text = "Loading service configuration...";
            idServiceDetail.ForeColor = TextMuted;
            idServiceDetail.Location = new Point(20, 50);
            idServiceDetail.AutoSize = true;
            info.Controls.Add(idServiceDetail);
            info.Controls.Add(new Label { Text = "SanaDesk-Relay", ForeColor = TextMain, Font = new Font("Segoe UI", 12F, FontStyle.Bold), Location = new Point(475, 18), AutoSize = true });
            relayServiceDetail.Text = "Loading service configuration...";
            relayServiceDetail.ForeColor = TextMuted;
            relayServiceDetail.Location = new Point(475, 50);
            relayServiceDetail.AutoSize = true;
            info.Controls.Add(relayServiceDetail);

            var install = new Panel { Location = new Point(0, 226), Size = new Size(900, 176), BackColor = PanelBg };
            page.Controls.Add(install);
            install.Controls.Add(new Label { Text = "Service setup", ForeColor = TextMain, Font = new Font("Segoe UI", 12F, FontStyle.Bold), Location = new Point(20, 18), AutoSize = true });
            install.Controls.Add(new Label
            {
                Text = "Install registers both Windows services as Automatic. ID starts after Relay. Uninstall removes service registrations only.",
                ForeColor = TextMuted, Location = new Point(20, 50), AutoSize = true
            });
            install.Controls.Add(MakeButton("Install / Repair services", Accent, delegate { InstallServices(); }, 20, 100, 220, 42));
            install.Controls.Add(MakeButton("Uninstall services", Color.FromArgb(83, 54, 68), delegate { UninstallServices(); }, 254, 100, 180, 42));
            install.Controls.Add(MakeButton("Refresh status", PanelAlt, delegate { RefreshAll(); }, 448, 100, 140, 42));
        }

        private void BuildNetworkPage()
        {
            var page = new Panel();
            AddPage("Network", page);
            page.Controls.Add(Heading("Network and ports"));
            page.Controls.Add(Subheading("A port is shown as Listening only when a process has actually bound it.", 3, 42));

            portsGrid.Location = new Point(0, 82);
            portsGrid.Size = new Size(930, 360);
            portsGrid.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right | AnchorStyles.Bottom;
            portsGrid.AllowUserToAddRows = false;
            portsGrid.AllowUserToDeleteRows = false;
            portsGrid.AllowUserToResizeRows = false;
            portsGrid.ReadOnly = true;
            portsGrid.RowHeadersVisible = false;
            portsGrid.SelectionMode = DataGridViewSelectionMode.FullRowSelect;
            portsGrid.MultiSelect = false;
            portsGrid.BackgroundColor = PanelBg;
            portsGrid.BorderStyle = BorderStyle.None;
            portsGrid.GridColor = Color.FromArgb(38, 54, 76);
            portsGrid.EnableHeadersVisualStyles = false;
            portsGrid.ColumnHeadersDefaultCellStyle.BackColor = PanelAlt;
            portsGrid.ColumnHeadersDefaultCellStyle.ForeColor = TextMain;
            portsGrid.ColumnHeadersDefaultCellStyle.Font = new Font("Segoe UI", 9F, FontStyle.Bold);
            portsGrid.DefaultCellStyle.BackColor = PanelBg;
            portsGrid.DefaultCellStyle.ForeColor = TextMain;
            portsGrid.DefaultCellStyle.SelectionBackColor = Color.FromArgb(32, 63, 83);
            portsGrid.DefaultCellStyle.SelectionForeColor = TextMain;
            portsGrid.RowTemplate.Height = 34;
            portsGrid.Columns.Add("protocol", "Protocol");
            portsGrid.Columns.Add("port", "Port");
            portsGrid.Columns.Add("purpose", "Purpose");
            portsGrid.Columns.Add("status", "Status");
            portsGrid.Columns.Add("bound", "Bound address");
            portsGrid.Columns[0].Width = 110;
            portsGrid.Columns[1].Width = 90;
            portsGrid.Columns[2].Width = 235;
            portsGrid.Columns[3].Width = 140;
            portsGrid.Columns[4].AutoSizeMode = DataGridViewAutoSizeColumnMode.Fill;
            page.Controls.Add(portsGrid);
            page.Controls.Add(MakeButton("Refresh ports", Accent, delegate { RefreshPorts(); }, 0, 462, 145, 38));
        }

        private void BuildLogsPage()
        {
            var page = new Panel();
            AddPage("Logs", page);
            page.Controls.Add(Heading("Server logs"));
            page.Controls.Add(Subheading("Read the current service output and error logs.", 3, 42));
            logService.DropDownStyle = ComboBoxStyle.DropDownList;
            logService.Items.Add("SanaDesk-ID");
            logService.Items.Add("SanaDesk-Relay");
            logService.SelectedIndex = 0;
            logService.Location = new Point(2, 66);
            logService.Width = 175;
            logService.BackColor = PanelAlt;
            logService.ForeColor = TextMain;
            page.Controls.Add(logService);
            page.Controls.Add(MakeButton("Refresh logs", Accent, delegate { RefreshLogs(); }, 192, 62, 130, 34));
            page.Controls.Add(MakeButton("Open logs folder", PanelAlt, delegate
            {
                string dir = Path.Combine(root, "logs");
                if (!Directory.Exists(dir)) Directory.CreateDirectory(dir);
                Process.Start("explorer.exe", dir);
            }, 334, 62, 150, 34));

            logText.Location = new Point(0, 112);
            logText.Size = new Size(930, 500);
            logText.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right | AnchorStyles.Bottom;
            logText.Multiline = true;
            logText.ReadOnly = true;
            logText.ScrollBars = ScrollBars.Both;
            logText.WordWrap = false;
            logText.BackColor = Color.FromArgb(8, 14, 25);
            logText.ForeColor = Color.FromArgb(190, 216, 207);
            logText.Font = new Font("Consolas", 9F);
            logText.BorderStyle = BorderStyle.FixedSingle;
            page.Controls.Add(logText);
            logService.SelectedIndexChanged += delegate { RefreshLogs(); };
        }

        private void BuildSettingsPage()
        {
            var page = new Panel();
            AddPage("Settings", page);
            page.Controls.Add(Heading("Server settings"));
            page.Controls.Add(Subheading("View the deployed endpoint and public identity.", 3, 42));

            var card = new Panel { Location = new Point(0, 82), Size = new Size(900, 400), BackColor = PanelBg };
            page.Controls.Add(card);
            card.Controls.Add(new Label { Text = "Relay endpoint host", ForeColor = TextMain, Font = new Font("Segoe UI", 10F, FontStyle.Bold), Location = new Point(22, 22), AutoSize = true });
            endpointText.Location = new Point(22, 55);
            endpointText.Size = new Size(390, 34);
            endpointText.Font = new Font("Segoe UI", 10F);
            endpointText.BackColor = PanelAlt;
            endpointText.ForeColor = TextMain;
            endpointText.BorderStyle = BorderStyle.FixedSingle;
            card.Controls.Add(endpointText);
            card.Controls.Add(new Label
            {
                Text = "SanaDesk-ID will use this host as its Relay address on TCP 9951. Saving updates the ID service parameters.",
                ForeColor = TextMuted, Location = new Point(22, 96), AutoSize = true
            });
            card.Controls.Add(MakeButton("Save endpoint", Accent, delegate { SaveEndpoint(); }, 22, 132, 150, 39));

            card.Controls.Add(new Label { Text = "Current public key", ForeColor = TextMain, Font = new Font("Segoe UI", 10F, FontStyle.Bold), Location = new Point(22, 202), AutoSize = true });
            publicKeyText.Location = new Point(22, 234);
            publicKeyText.Size = new Size(830, 34);
            publicKeyText.Font = new Font("Consolas", 9F);
            publicKeyText.ReadOnly = true;
            publicKeyText.BackColor = Color.FromArgb(11, 19, 32);
            publicKeyText.ForeColor = TextMuted;
            publicKeyText.BorderStyle = BorderStyle.FixedSingle;
            card.Controls.Add(publicKeyText);
            card.Controls.Add(new Label
            {
                Text = "The private key is never displayed or changed by this manager.",
                ForeColor = TextMuted, Location = new Point(22, 274), AutoSize = true
            });
            card.Controls.Add(new Label { Text = "Server folder", ForeColor = TextMain, Font = new Font("Segoe UI", 10F, FontStyle.Bold), Location = new Point(22, 320), AutoSize = true });
            installPathText.Text = root;
            installPathText.Location = new Point(22, 350);
            installPathText.AutoSize = true;
            installPathText.ForeColor = TextMuted;
            card.Controls.Add(installPathText);
            card.Controls.Add(MakeButton("Open folder", PanelAlt, delegate { OpenRootFolder(); }, 720, 340, 130, 36));
        }

        private Button MakeButton(string text, Color color, Action action, int x, int y, int width, int height)
        {
            var button = new Button
            {
                Text = text,
                Location = new Point(x, y),
                Size = new Size(width, height),
                BackColor = color,
                ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat,
                Font = new Font("Segoe UI", 8.5F, FontStyle.Bold),
                Cursor = Cursors.Hand,
                UseVisualStyleBackColor = false
            };
            button.FlatAppearance.BorderSize = 0;
            button.FlatAppearance.MouseOverBackColor = ControlPaint.Light(color, 0.12F);
            button.Click += delegate
            {
                try { action(); }
                catch (Exception ex) { MessageBox.Show(this, ex.Message, "SanaDesk Server Manager", MessageBoxButtons.OK, MessageBoxIcon.Error); }
            };
            return button;
        }

        private static string Quote(string value)
        {
            string safe = value.TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar);
            return "\"" + safe.Replace("\"", "\\\"") + "\"";
        }

        private string NssmPath { get { return Path.Combine(root, "nssm.exe"); } }

        private string RunProcess(string file, string arguments)
        {
            var info = new ProcessStartInfo
            {
                FileName = file,
                Arguments = arguments,
                UseShellExecute = false,
                CreateNoWindow = true,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                WorkingDirectory = root
            };
            using (var process = Process.Start(info))
            {
                if (process == null) throw new InvalidOperationException("Could not start " + file);
                string output = process.StandardOutput.ReadToEnd();
                string error = process.StandardError.ReadToEnd();
                process.WaitForExit();
                if (process.ExitCode != 0)
                    throw new InvalidOperationException(Path.GetFileName(file) + " failed (" + process.ExitCode + "): " + (error + Environment.NewLine + output).Trim());
                return (output + Environment.NewLine + error).Trim();
            }
        }

        private string RunNssm(string arguments)
        {
            if (!File.Exists(NssmPath)) throw new FileNotFoundException("nssm.exe was not found beside SanaDesk Server Manager.", NssmPath);
            return RunProcess(NssmPath, arguments);
        }

        private bool ServiceExists(string name)
        {
            ServiceController[] all = ServiceController.GetServices();
            try { return all.Any(s => string.Equals(s.ServiceName, name, StringComparison.OrdinalIgnoreCase)); }
            finally { foreach (ServiceController service in all) service.Dispose(); }
        }

        private ServiceControllerStatus? GetServiceStatus(string name)
        {
            if (!ServiceExists(name)) return null;
            using (var service = new ServiceController(name))
            {
                service.Refresh();
                return service.Status;
            }
        }

        private string GetStatusText(string name)
        {
            var status = GetServiceStatus(name);
            if (!status.HasValue) return "NOT INSTALLED";
            return status.Value.ToString().ToUpperInvariant();
        }

        private void SetStatusLabel(Label label, string serviceName)
        {
            string value = GetStatusText(serviceName);
            label.Text = value;
            label.ForeColor = value == "RUNNING" ? Good : value == "NOT INSTALLED" ? Bad : Warn;
        }

        private void RefreshAll()
        {
            if (refreshing || IsDisposed) return;
            refreshing = true;
            try
            {
                SetStatusLabel(idOverviewStatus, IdService);
                SetStatusLabel(relayOverviewStatus, RelayService);
                string id = GetStatusText(IdService);
                string relay = GetStatusText(RelayService);
                if (id == "RUNNING" && relay == "RUNNING")
                {
                    overallStatus.Text = "●  ALL SERVICES RUNNING";
                    overallStatus.ForeColor = Good;
                }
                else if (id == "NOT INSTALLED" && relay == "NOT INSTALLED")
                {
                    overallStatus.Text = "●  SERVICES NOT INSTALLED";
                    overallStatus.ForeColor = Warn;
                }
                else
                {
                    overallStatus.Text = "●  SERVER NEEDS ATTENTION";
                    overallStatus.ForeColor = Warn;
                }

                idServiceDetail.Text = "Status: " + id + "     Startup: " + GetStartupType(IdService) + "     Depends on: SanaDesk-Relay";
                relayServiceDetail.Text = "Status: " + relay + "     Startup: " + GetStartupType(RelayService) + "     Port: TCP 9951";
                if (pages.ContainsKey("Network") && pages["Network"].Visible) RefreshPorts();
                if (pages.ContainsKey("Logs") && pages["Logs"].Visible) RefreshLogs();
                LoadSettingsValues();
            }
            catch (Exception ex)
            {
                overallStatus.Text = "●  STATUS CHECK FAILED";
                overallStatus.ForeColor = Bad;
                Debug.WriteLine(ex);
            }
            finally { refreshing = false; }
        }

        private string GetStartupType(string serviceName)
        {
            if (!ServiceExists(serviceName)) return "—";
            try
            {
                string result = RunProcess("sc.exe", "qc " + serviceName);
                return result.IndexOf("AUTO_START", StringComparison.OrdinalIgnoreCase) >= 0 ? "Automatic" :
                    result.IndexOf("DEMAND_START", StringComparison.OrdinalIgnoreCase) >= 0 ? "Manual" : "Other";
            }
            catch { return "Unknown"; }
        }

        private void StartOne(string name)
        {
            if (!ServiceExists(name)) throw new InvalidOperationException(name + " is not installed. Use Install / Repair services first.");
            using (var service = new ServiceController(name))
            {
                service.Refresh();
                if (service.Status == ServiceControllerStatus.Running) return;
                if (service.Status == ServiceControllerStatus.StartPending) service.WaitForStatus(ServiceControllerStatus.Running, TimeSpan.FromSeconds(25));
                else
                {
                    service.Start();
                    service.WaitForStatus(ServiceControllerStatus.Running, TimeSpan.FromSeconds(25));
                }
            }
        }

        private void StopOne(string name)
        {
            if (!ServiceExists(name)) return;
            using (var service = new ServiceController(name))
            {
                service.Refresh();
                if (service.Status == ServiceControllerStatus.Stopped) return;
                if (service.Status == ServiceControllerStatus.StopPending) service.WaitForStatus(ServiceControllerStatus.Stopped, TimeSpan.FromSeconds(25));
                else
                {
                    service.Stop();
                    service.WaitForStatus(ServiceControllerStatus.Stopped, TimeSpan.FromSeconds(25));
                }
            }
        }

        private void StartAllServices()
        {
            StartOne(RelayService);
            StartOne(IdService);
            RefreshAll();
        }

        private void StopAllServices()
        {
            StopOne(IdService);
            StopOne(RelayService);
            RefreshAll();
        }

        private void RestartAllServices()
        {
            StopAllServices();
            StartAllServices();
        }

        private void ChangeService(string name, bool start)
        {
            if (start) StartOne(name);
            else StopOne(name);
            RefreshAll();
        }

        private void RestartService(string name)
        {
            if (name == RelayService && GetServiceStatus(IdService) == ServiceControllerStatus.Running)
            {
                StopOne(IdService);
                StopOne(RelayService);
                StartOne(RelayService);
                StartOne(IdService);
            }
            else
            {
                StopOne(name);
                StartOne(name);
            }
            RefreshAll();
        }

        private void RemoveOne(string name)
        {
            if (!ServiceExists(name)) return;
            try { StopOne(name); } catch { }
            RunNssm("remove " + name + " confirm");
        }

        private void InstallServices()
        {
            string idExe = Path.Combine(root, "SanaDesk-ID.exe");
            string relayExe = Path.Combine(root, "SanaDesk-Relay.exe");
            if (!File.Exists(idExe) || !File.Exists(relayExe))
                throw new FileNotFoundException("SanaDesk-ID.exe and SanaDesk-Relay.exe must be in the same folder as this manager.");
            if (!File.Exists(Path.Combine(root, "id_ed25519")) || !File.Exists(Path.Combine(root, "id_ed25519.pub")))
                throw new FileNotFoundException("The existing id_ed25519 and id_ed25519.pub key files are required. Copy the current key pair here; do not generate a new key.");
            if (!File.Exists(NssmPath)) throw new FileNotFoundException("nssm.exe was not found beside this manager.");
            string host = GetConfiguredHost();
            string logs = Path.Combine(root, "logs");
            Directory.CreateDirectory(logs);

            if (MessageBox.Show(this, "Install or repair SanaDesk-ID and SanaDesk-Relay as Automatic Windows services?\n\nThe existing key pair and server files will be preserved.", "Install SanaDesk services", MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes)
                return;

            RemoveOne(IdService);
            RemoveOne(RelayService);

            RunNssm("install " + RelayService + " " + Quote(relayExe) + " -p 9951");
            ConfigureService(RelayService, "SanaDesk Relay Server", "SanaDesk encrypted remote desktop relay service.", logs);
            RunNssm("install " + IdService + " " + Quote(idExe) + " -p 9950 -r " + Quote(host + ":9951"));
            ConfigureService(IdService, "SanaDesk ID Server", "SanaDesk ID and rendezvous service.", logs);
            RunNssm("set " + IdService + " DependOnService " + RelayService);

            StartAllServices();
            MessageBox.Show(this, "Both SanaDesk services have been installed and started.\n\nStartup type: Automatic\nOrder: Relay, then ID\nThe services will start automatically with Windows.", "Installation complete", MessageBoxButtons.OK, MessageBoxIcon.Information);
            RefreshAll();
        }

        private void ConfigureService(string name, string displayName, string description, string logs)
        {
            RunNssm("set " + name + " DisplayName " + Quote(displayName));
            RunNssm("set " + name + " Description " + Quote(description));
            RunNssm("set " + name + " AppDirectory " + Quote(root));
            RunNssm("set " + name + " Start SERVICE_AUTO_START");
            RunNssm("set " + name + " AppExit Default Restart");
            RunNssm("set " + name + " AppRestartDelay 5000");
            RunNssm("set " + name + " AppStdout " + Quote(Path.Combine(logs, name + ".log")));
            RunNssm("set " + name + " AppStderr " + Quote(Path.Combine(logs, name + "-error.log")));
            RunNssm("set " + name + " AppRotateFiles 1");
            RunNssm("set " + name + " AppRotateOnline 1");
            RunNssm("set " + name + " AppRotateBytes 10485760");
        }

        private void UninstallServices()
        {
            if (MessageBox.Show(this, "Remove the SanaDesk-ID and SanaDesk-Relay Windows service registrations?\n\nServer executables, logs and keys will NOT be deleted.", "Uninstall SanaDesk services", MessageBoxButtons.YesNo, MessageBoxIcon.Warning) != DialogResult.Yes)
                return;
            RemoveOne(IdService);
            RemoveOne(RelayService);
            RefreshAll();
            MessageBox.Show(this, "SanaDesk service registrations were removed. Your server files, logs and key pair were kept.", "Uninstall complete", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }

        private string GetConfiguredHost()
        {
            string args = "";
            if (ServiceExists(IdService))
            {
                try { args = RunNssm("get " + IdService + " AppParameters"); }
                catch { }
            }
            Match match = Regex.Match(args, @"-r\s+""?([^""\s]+):9951""?", RegexOptions.IgnoreCase);
            if (match.Success) return match.Groups[1].Value;
            return DefaultHost;
        }

        private void LoadSettingsValues()
        {
            if (endpointText.Text.Length == 0) endpointText.Text = GetConfiguredHost();
            string pubPath = Path.Combine(root, "id_ed25519.pub");
            if (File.Exists(pubPath))
            {
                try { publicKeyText.Text = File.ReadAllText(pubPath).Trim(); }
                catch { publicKeyText.Text = "Unable to read public key file."; }
            }
            else publicKeyText.Text = "Public key file not found in this folder.";
            installPathText.Text = root;
        }

        private void SaveEndpoint()
        {
            string host = endpointText.Text.Trim();
            if (host.Length == 0 || host.Contains(" ") || host.Contains("/") || host.Contains("\\"))
                throw new InvalidOperationException("Enter a valid server IP address or hostname.");
            IPAddress address;
            if (!IPAddress.TryParse(host, out address) && Uri.CheckHostName(host) == UriHostNameType.Unknown)
                throw new InvalidOperationException("Enter a valid IPv4 address or DNS hostname.");
            if (!ServiceExists(IdService)) throw new InvalidOperationException("SanaDesk-ID service is not installed. Install the services first.");
            bool wasRunning = GetServiceStatus(IdService) == ServiceControllerStatus.Running;
            if (MessageBox.Show(this, "Update the Relay address to " + host + ":9951?\n\nThe ID service will be restarted if it is currently running.", "Save server endpoint", MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes)
                return;
            RunNssm("set " + IdService + " AppParameters " + Quote("-p 9950 -r \"" + host + ":9951\""));
            if (wasRunning) RestartService(IdService);
            RefreshAll();
            MessageBox.Show(this, "The ID service parameters were updated.", "Settings saved", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }

        private void RefreshPorts()
        {
            if (portsGrid.Columns.Count == 0) return;
            portsGrid.Rows.Clear();
            var tcp = IPGlobalProperties.GetIPGlobalProperties().GetActiveTcpListeners();
            var udp = IPGlobalProperties.GetIPGlobalProperties().GetActiveUdpListeners();
            AddPortRow("TCP", 9950, "ID / rendezvous", tcp);
            AddPortRow("UDP", 9950, "ID / rendezvous", udp);
            AddPortRow("TCP", 9951, "Relay", tcp);
            AddPortRow("TCP", 9952, "WebSocket ID", tcp);
            AddPortRow("TCP", 9953, "WebSocket Relay", tcp);
            AddPortRow("UDP", 9949, "NAT test", udp);
        }

        private void AddPortRow(string protocol, int port, string purpose, IPEndPoint[] listeners)
        {
            var matches = listeners.Where(x => x.Port == port).ToArray();
            string status = matches.Length > 0 ? "LISTENING" : "NOT LISTENING";
            string bound = matches.Length > 0 ? string.Join(", ", matches.Select(x => x.Address.ToString()).Distinct().ToArray()) : "—";
            int index = portsGrid.Rows.Add(protocol, port, purpose, status, bound);
            portsGrid.Rows[index].Cells[3].Style.ForeColor = matches.Length > 0 ? Good : Warn;
        }

        private void RefreshLogs()
        {
            if (logService.SelectedItem == null) return;
            string name = logService.SelectedItem.ToString();
            string file = Path.Combine(root, "logs", name + ".log");
            string errorFile = Path.Combine(root, "logs", name + "-error.log");
            var builder = new StringBuilder();
            builder.AppendLine("=== " + name + " standard output ===");
            AppendTail(builder, file);
            builder.AppendLine();
            builder.AppendLine("=== " + name + " errors ===");
            AppendTail(builder, errorFile);
            string next = builder.ToString();
            if (!string.Equals(logText.Text, next, StringComparison.Ordinal))
            {
                logText.Text = next;
                logText.SelectionStart = logText.TextLength;
                logText.ScrollToCaret();
            }
        }

        private void AppendTail(StringBuilder builder, string path)
        {
            if (!File.Exists(path))
            {
                builder.AppendLine("No log file has been created yet: " + path);
                return;
            }
            try
            {
                string[] lines = File.ReadAllLines(path);
                int start = Math.Max(0, lines.Length - 250);
                for (int i = start; i < lines.Length; i++) builder.AppendLine(lines[i]);
            }
            catch (Exception ex) { builder.AppendLine("Unable to read log: " + ex.Message); }
        }

        private void OpenRootFolder()
        {
            Process.Start("explorer.exe", root);
        }
    }
}
