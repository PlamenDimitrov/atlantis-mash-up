using System.Diagnostics;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace Wsm;

/// What WSM remembers, in wsm.json next to the program.
sealed class Settings
{
    static readonly string File_ = Path.Combine(AppContext.BaseDirectory, "wsm.json");
    public sealed class Data
    {
        public List<string> Allowed { get; set; } = new();
        public string Package { get; set; } = "com.atlantismashup.game";
    }
    readonly Data data = Load();
    volatile HashSet<string> allowed;

    public Settings() => allowed = data.Allowed.ToHashSet();

    static Data Load()
    {
        try { return JsonSerializer.Deserialize<Data>(File.ReadAllText(File_)) ?? new Data(); }
        catch (Exception e) when (e is IOException or JsonException or UnauthorizedAccessException) { return new Data(); }
    }

    public IReadOnlySet<string> Allowed => allowed;
    public string Package => data.Package;
    public string Root { get; init; } = "";
    /// Only from the command line, to try the gateway on a loopback address.
    public string? TestAddress { get; init; }

    public void Allow(string ip) => Edit(list => { if (!list.Contains(ip)) list.Add(ip); });
    public void Forget(string ip) => Edit(list => list.Remove(ip));

    void Edit(Action<List<string>> change)
    {
        lock (data)
        {
            change(data.Allowed);
            allowed = data.Allowed.ToHashSet();
            File.WriteAllText(File_, JsonSerializer.Serialize(data, new JsonSerializerOptions { WriteIndented = true }));
        }
    }

    /// The folder that holds server/compose.yaml, searched upwards from the program.
    public static string FindRoot()
    {
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir != null; dir = dir.Parent)
            if (File.Exists(Path.Combine(dir.FullName, "server", "compose.yaml"))) return dir.FullName;
        return "";
    }
}

static class Run
{
    /// No shell in between: the arguments reach the program exactly as given.
    public static async Task<(bool Ok, string Output)> Go(string program, int seconds, params string[] args)
    {
        var info = new ProcessStartInfo(program) { UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true, RedirectStandardError = true };
        foreach (var a in args) info.ArgumentList.Add(a);
        try
        {
            using var process = Process.Start(info)!;
            var output = process.StandardOutput.ReadToEndAsync();
            var errors = process.StandardError.ReadToEndAsync();
            using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(seconds));
            try { await process.WaitForExitAsync(limit.Token); }
            catch (OperationCanceledException) { process.Kill(); return (false, $"No answer after {seconds} s"); }
            // adb's background server can keep the pipes open, so do not wait for them for ever.
            var text = Task.WhenAll(output, errors);
            if (await Task.WhenAny(text, Task.Delay(2000)) != text) return (process.ExitCode == 0, "");
            return (process.ExitCode == 0, (output.Result + errors.Result).Trim());
        }
        catch (System.ComponentModel.Win32Exception e) { return (false, $"{Path.GetFileName(program)}: {e.Message}"); }
    }
}

sealed class Adb
{
    static readonly string Exe = Find();
    static string Find()
    {
        var sdk = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Android", "Sdk", "platform-tools", "adb.exe");
        return File.Exists(sdk) ? sdk : "adb";
    }

    readonly Settings settings;
    public Adb(Settings settings) => this.settings = settings;

    public record Device(string Serial, string State, string Model, bool Reversed);
    public record Found(string Name, string Kind, string Address);

    static string Serial(string s) => Regex.IsMatch(s, @"\A[A-Za-z0-9._:\-]{1,80}\z") && s[0] != '-' ? s : throw new ArgumentException("Bad device name");
    static string Endpoint(string s) => Regex.IsMatch(s, @"\A[0-9]{1,3}(\.[0-9]{1,3}){3}:[0-9]{1,5}\z") ? s : throw new ArgumentException("Give the address as IP:port");

    public async Task<List<Device>> Devices()
    {
        var (ok, text) = await Run.Go(Exe, 20, "devices", "-l");
        var list = new List<Device>();
        if (!ok) return list;
        foreach (Match m in Regex.Matches(text, @"^(\S+)\s+(device|offline|unauthorized)\b(.*)$", RegexOptions.Multiline))
        {
            var reversed = m.Groups[2].Value == "device" && (await Run.Go(Exe, 10, "-s", m.Groups[1].Value, "reverse", "--list")).Output.Contains($"tcp:{Gateway.HttpPort}");
            var model = Regex.Match(m.Groups[3].Value, @"model:(\S+)").Groups[1].Value.Replace('_', ' ');
            list.Add(new Device(m.Groups[1].Value, m.Groups[2].Value, model, reversed));
        }
        return list;
    }

    /// Phones announcing "Wireless debugging" on this network.
    public async Task<List<Found>> Announced() => Regex
        .Matches((await Run.Go(Exe, 10, "mdns", "services")).Output, @"^(\S+)\s+_adb[\w\-]*?(pairing|connect)?\._tcp\.?\s+([0-9.]+:[0-9]+)", RegexOptions.Multiline)
        .Select(m => new Found(m.Groups[1].Value, m.Groups[2].Value == "pairing" ? "pairing" : "connect", m.Groups[3].Value)).ToList();

    public Task<(bool, string)> Pair(string address, string code) =>
        Regex.IsMatch(code, @"\A[0-9]{6}\z") ? Say("pair", Run.Go(Exe, 30, "pair", Endpoint(address), code), "Successfully")
        : throw new ArgumentException("The pairing code has 6 digits");

    public Task<(bool, string)> Connect(string address) => Say("connect", Run.Go(Exe, 30, "connect", Endpoint(address)), "connected to");
    public Task<(bool, string)> Disconnect(string serial) => Say("disconnect", Run.Go(Exe, 20, "disconnect", Serial(serial)), "disconnected");

    /// Sends the phone's 127.0.0.1:8095 through adb to the gateway, so no port is opened on this PC.
    public Task<(bool, string)> Reverse(string serial, bool on) => Say("reverse", on
        ? Run.Go(Exe, 20, "-s", Serial(serial), "reverse", $"tcp:{Gateway.HttpPort}", $"tcp:{Gateway.AdbPort}")
        : Run.Go(Exe, 20, "-s", Serial(serial), "reverse", "--remove", $"tcp:{Gateway.HttpPort}"), "");

    public List<string> Packages()
    {
        var out_ = Path.Combine(settings.Root, "package", "out");
        if (settings.Root == "" || !Directory.Exists(out_)) return new();
        return Directory.EnumerateFiles(out_, "*.apk", SearchOption.AllDirectories)
            .OrderByDescending(File.GetLastWriteTime).Select(f => Path.GetRelativePath(out_, f)).ToList();
    }

    /// Only a package this project built can be installed; the name must be one Packages() lists.
    public Task<(bool, string)> Install(string serial, string apk)
    {
        if (!Packages().Contains(apk)) throw new ArgumentException("No such package in package/out");
        return Say("install", Run.Go(Exe, 600, "-s", Serial(serial), "install", "-r", Path.Combine(settings.Root, "package", "out", apk)), "Success");
    }

    public Task<(bool, string)> Launch(string serial) => Say("start", Run.Go(Exe, 30, "-s", Serial(serial), "shell", "monkey", "-p",
        Regex.IsMatch(settings.Package, @"\A[A-Za-z0-9_.]+\z") ? settings.Package : throw new ArgumentException("Bad package name"),
        "-c", "android.intent.category.LAUNCHER", "1"), "Events injected");

    static async Task<(bool, string)> Say(string what, Task<(bool Ok, string Output)> run, string success)
    {
        var (ok, text) = await run;
        ok &= text.Contains(success, StringComparison.OrdinalIgnoreCase);
        return (ok, text == "" ? $"{what}: {(ok ? "done" : "failed")}" : text);
    }
}

static class Neighbours
{
    /// Devices this PC has recently heard on the same network.
    public static async Task<List<string>> On(string? lanAddress)
    {
        if (lanAddress == null) return new();
        var prefix = lanAddress[..(lanAddress.LastIndexOf('.') + 1)];
        var (_, text) = await Run.Go("arp", 10, "-a");
        return Regex.Matches(text, @"^\s*([0-9.]+)\s+([0-9a-f\-]{17})\s+\w+", RegexOptions.Multiline | RegexOptions.IgnoreCase)
            .Select(m => (Ip: m.Groups[1].Value, Mac: m.Groups[2].Value.ToLowerInvariant()))
            .Where(n => n.Ip.StartsWith(prefix) && n.Ip != lanAddress && n.Mac != "ff-ff-ff-ff-ff-ff")
            .Select(n => n.Ip).Distinct().ToList();
    }
}

sealed class GameServer
{
    static readonly HttpClient http = new() { Timeout = TimeSpan.FromSeconds(2) };
    readonly Settings settings;
    public GameServer(Settings settings) => this.settings = settings;

    public async Task<bool> Up()
    {
        try { return (await http.GetAsync("http://127.0.0.1:8095/admin/api/meta")).IsSuccessStatusCode; }
        catch (Exception e) when (e is HttpRequestException or TaskCanceledException) { return false; }
    }

    public async Task<(bool, string)> Set(bool start)
    {
        if (settings.Root == "") return (false, "Cannot find server/compose.yaml");
        var compose = Path.Combine(settings.Root, "server", "compose.yaml");
        var (ok, text) = start
            ? await Run.Go("docker", 600, "compose", "-f", compose, "up", "-d", "--build", "--wait")
            : await Run.Go("docker", 120, "compose", "-f", compose, "stop");
        return (ok, ok ? (start ? "Server started" : "Server stopped") : text);
    }
}
