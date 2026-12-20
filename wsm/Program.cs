using System.Diagnostics;

namespace Wsm;

static class Program
{
    [STAThread]
    static void Main(string[] args)
    {
        using var one = new Mutex(true, "AtlantisMashUp.WSM", out var first);
        if (!first)
        {
            // start.sh passes --quiet: it only wants WSM running.
            if (!args.Contains("--quiet")) MessageBox.Show("WSM is already running. Look for its icon near the clock.", "WSM");
            return;
        }

        string? Option(string name) => args.SkipWhile(a => a != name).Skip(1).FirstOrDefault();
        var test = Option("--test-address");
        var settings = new Settings
        {
            Root = Settings.FindRoot(),
            TestAddress = test != null && test.StartsWith("127.") ? test : null,
        };
        Certificates certificates;
        try { certificates = new Certificates(settings.Root); }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException or System.Security.Cryptography.CryptographicException)
        {
            MessageBox.Show("WSM could not prepare its certificates: " + e.Message, "WSM");
            return;
        }
        var gateway = new Gateway(settings, certificates);
        var server = new GameServer(settings);
        try
        {
            // Off this thread, or waiting here would block the continuations they need.
            Task.Run(async () =>
            {
                await gateway.StartLocal();
                await ControlApi.Start(gateway, new Adb(settings), server, settings, certificates);
            }).GetAwaiter().GetResult();
        }
        catch (IOException e)
        {
            MessageBox.Show("WSM could not start: " + e.Message, "WSM");
            return;
        }

        ApplicationConfiguration.Initialize();
        using var window = new Window(gateway, server, settings, args.Contains("--show"));
        Application.Run(window);
    }
}

/// A small window that lives in the tray. Everything else is on the admin page.
sealed class Window : Form
{
    readonly Gateway gateway;
    readonly GameServer server;
    readonly Settings settings;
    readonly NotifyIcon tray = new() { Visible = true };
    readonly Label status = new() { AutoSize = true };
    readonly ComboBox addresses = new() { DropDownStyle = ComboBoxStyle.DropDownList, Width = 200 };
    readonly Button toggle = new() { AutoSize = true };
    readonly ListBox waiting = new() { Width = 360, Height = 90 };
    readonly ToolStripMenuItem menuToggle = new();
    readonly System.Windows.Forms.Timer tick = new() { Interval = 2000 };
    readonly Icon on = Dot(Color.LimeGreen), off = Dot(Color.Gray);
    bool showAtStart, quitting;

    public Window(Gateway gateway, GameServer server, Settings settings, bool show)
    {
        this.gateway = gateway;
        this.server = server;
        this.settings = settings;
        showAtStart = show;

        Text = "WSM - Windows Server Manager";
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;
        AutoSize = true;
        AutoSizeMode = AutoSizeMode.GrowAndShrink;
        StartPosition = FormStartPosition.CenterScreen;

        var panel = new FlowLayoutPanel { FlowDirection = FlowDirection.TopDown, AutoSize = true, WrapContents = false, Padding = new Padding(12) };
        var row = new FlowLayoutPanel { AutoSize = true };
        row.Controls.AddRange(new Control[] { addresses, toggle });
        var allow = Button("Allow selected device", () => { if (waiting.SelectedItem is string ip) gateway.Allow(ip); });
        var links = new FlowLayoutPanel { AutoSize = true };
        links.Controls.Add(Button("Open admin page", OpenAdmin));
        links.Controls.Add(Button("Start server", () => _ = Server(true)));
        links.Controls.Add(Button("Stop server", () => _ = Server(false)));
        panel.Controls.AddRange(new Control[] { status, row, new Label { Text = "Devices waiting to be allowed:", AutoSize = true }, waiting, allow, links });
        Controls.Add(panel);

        toggle.Click += async (_, _) => await Toggle();
        menuToggle.Click += async (_, _) => await Toggle();
        var menu = new ContextMenuStrip();
        menu.Items.Add("Open WSM", null, (_, _) => Reveal());
        menu.Items.Add(menuToggle);
        menu.Items.Add("Open admin page", null, (_, _) => OpenAdmin());
        menu.Items.Add("Exit", null, async (_, _) => { await gateway.Stop(); quitting = true; Close(); });
        tray.ContextMenuStrip = menu;
        tray.DoubleClick += (_, _) => Reveal();

        gateway.Changed += () => { if (IsHandleCreated) BeginInvoke(Redraw); };
        tick.Tick += (_, _) => Redraw();
        tick.Start();
        _ = Handle; // created now, so changes reach the tray while the window is hidden
        Redraw();
    }

    static Button Button(string text, Action click)
    {
        var button = new Button { Text = text, AutoSize = true };
        button.Click += (_, _) => click();
        return button;
    }

    static Icon Dot(Color color)
    {
        using var bitmap = new Bitmap(32, 32);
        using (var g = Graphics.FromImage(bitmap))
        {
            g.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
            using var brush = new SolidBrush(color);
            g.FillEllipse(brush, 3, 3, 26, 26);
        }
        return Icon.FromHandle(bitmap.GetHicon());
    }

    void Redraw()
    {
        var open = gateway.Exposed;
        var text = open ? $"Open on {gateway.Address}:{Gateway.HttpPort} until {gateway.Until:HH:mm}" : "Closed: only this PC can reach the server";
        status.Text = text;
        tray.Icon = open ? on : off;
        tray.Text = open ? $"WSM: open until {gateway.Until:HH:mm}" : "WSM: closed";
        toggle.Text = menuToggle.Text = open ? "Stop exposing" : "Expose to my network";

        var found = Gateway.LanAddresses();
        if (!found.SequenceEqual(addresses.Items.Cast<string>()))
        {
            addresses.Items.Clear();
            addresses.Items.AddRange(found.ToArray<object>());
            if (found.Count > 0) addresses.SelectedIndex = 0;
        }
        var pending = gateway.Waiting.Keys.OrderBy(k => k).ToArray();
        if (!pending.SequenceEqual(waiting.Items.Cast<string>()))
        {
            var fresh = pending.Except(waiting.Items.Cast<string>()).FirstOrDefault();
            waiting.Items.Clear();
            waiting.Items.AddRange(pending.ToArray<object>());
            if (fresh != null) tray.ShowBalloonTip(5000, "WSM", $"{fresh} wants to connect. Open WSM to allow it.", ToolTipIcon.Info);
        }
    }

    async Task Toggle()
    {
        try
        {
            if (gateway.Exposed) await gateway.Stop();
            else if ((addresses.SelectedItem as string ?? settings.TestAddress) is { } ip) await gateway.Expose(ip, 120);
            else MessageBox.Show("This PC has no home network address.", "WSM");
        }
        catch (Exception e) when (e is IOException or InvalidOperationException or System.Net.Sockets.SocketException)
        {
            MessageBox.Show("Could not open the gateway: " + e.Message, "WSM");
        }
        Redraw();
    }

    async Task Server(bool start)
    {
        var (_, message) = await server.Set(start);
        tray.ShowBalloonTip(5000, "WSM", message.Length > 200 ? message[^200..] : message, ToolTipIcon.Info);
    }

    static void OpenAdmin() => Process.Start(new ProcessStartInfo("http://127.0.0.1:4215/network") { UseShellExecute = true });

    void Reveal()
    {
        showAtStart = true;
        Show();
        WindowState = FormWindowState.Normal;
        Activate();
    }

    protected override void SetVisibleCore(bool value) => base.SetVisibleCore(value && showAtStart);

    protected override void OnFormClosing(FormClosingEventArgs e)
    {
        if (!quitting && e.CloseReason == CloseReason.UserClosing) { e.Cancel = true; Hide(); return; }
        tray.Visible = false;
        base.OnFormClosing(e);
    }
}
