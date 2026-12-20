using System.Collections.Concurrent;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using System.Net.WebSockets;
using System.Text.RegularExpressions;

namespace Wsm;

/// The only thing another device can talk to. It passes the game's own requests on to the
/// server on 127.0.0.1 and nothing else: the admin API is never forwarded.
sealed class Gateway
{
    public const int HttpPort = 8095, UdpPort = 8096, AdbPort = 18095;
    const string Upstream = "127.0.0.1:8095";

    static readonly Regex Thumb = new(@"\A/game/api/items/[0-9]+/thumb\z");
    readonly HttpClient http = new() { Timeout = TimeSpan.FromSeconds(15) };
    readonly Settings settings;
    readonly Certificates certificates;
    System.Security.Cryptography.X509Certificates.X509Certificate2? certificate;
    readonly SemaphoreSlim gate = new(1, 1);
    WebApplication? local, lan;
    Socket? udp;
    CancellationTokenSource? running;
    System.Threading.Timer? autoOff;

    readonly ConcurrentDictionary<IPEndPoint, Relay> relays = new();
    public readonly ConcurrentDictionary<string, Pending> Waiting = new();
    readonly ConcurrentDictionary<string, List<DateTime>> logins = new();

    public long BytesIn, BytesOut, Blocked, Requests;
    int sockets;
    public int Sockets => sockets;
    public int UdpClients => relays.Count;
    public string? Address { get; private set; }
    public DateTime? Until { get; private set; }
    public bool Exposed => lan != null;
    public event Action? Changed;

    public record Pending(string Ip, int Tries, DateTime LastSeen);
    sealed record Relay(Socket Socket) { public long Seen = Environment.TickCount64; }

    public Gateway(Settings settings, Certificates certificates) => (this.settings, this.certificates) = (settings, certificates);

    /// IPv4 addresses of real network cards, home networks only.
    public static List<string> LanAddresses() => NetworkInterface.GetAllNetworkInterfaces()
        .Where(n => n.OperationalStatus == OperationalStatus.Up && n.NetworkInterfaceType != NetworkInterfaceType.Loopback)
        .Where(n => !Regex.IsMatch(n.Name + " " + n.Description, "vEthernet|WSL|Docker|Hyper-V|VirtualBox|VMware", RegexOptions.IgnoreCase))
        .OrderByDescending(n => n.GetIPProperties().GatewayAddresses.Count)
        .SelectMany(n => n.GetIPProperties().UnicastAddresses)
        .Where(a => a.Address.AddressFamily == AddressFamily.InterNetwork && IsPrivate(a.Address))
        .Select(a => a.Address.ToString()).ToList();

    static bool IsPrivate(IPAddress address)
    {
        var b = address.GetAddressBytes();
        return b[0] == 10 || (b[0] == 172 && b[1] >= 16 && b[1] <= 31) || (b[0] == 192 && b[1] == 168);
    }

    /// Loopback only, for "adb reverse": the phone reaches this through the adb connection.
    public async Task StartLocal()
    {
        local = Build(IPAddress.Loopback, AdbPort, checkDevice: false);
        await local.StartAsync();
    }

    public async Task Expose(string ip, int minutes)
    {
        if (!LanAddresses().Contains(ip) && ip != settings.TestAddress)
            throw new InvalidOperationException("Not a home network address of this PC");
        minutes = Math.Clamp(minutes, 5, 720);
        await gate.WaitAsync();
        try
        {
            await Close();
            var address = IPAddress.Parse(ip);
            certificate = certificates.For(address);
            var app = Build(address, HttpPort, checkDevice: true);
            try
            {
                udp = new Socket(AddressFamily.InterNetwork, SocketType.Dgram, ProtocolType.Udp);
                IgnoreResets(udp);
                udp.Bind(new IPEndPoint(address, UdpPort));
                await app.StartAsync();
            }
            catch
            {
                udp?.Dispose();
                udp = null;
                await app.DisposeAsync();
                throw;
            }
            lan = app;
            running = new CancellationTokenSource();
            _ = PumpDevices(udp, running.Token);
            _ = DropIdle(running.Token);
            Address = ip;
            Until = DateTime.Now.AddMinutes(minutes);
            autoOff = new System.Threading.Timer(_ => _ = Stop(), null, TimeSpan.FromMinutes(minutes), Timeout.InfiniteTimeSpan);
        }
        finally { gate.Release(); }
        Changed?.Invoke();
    }

    public async Task Stop()
    {
        await gate.WaitAsync();
        try { await Close(); }
        finally { gate.Release(); }
        Changed?.Invoke();
    }

    async Task Close()
    {
        autoOff?.Dispose();
        running?.Cancel();
        udp?.Dispose();
        udp = null;
        foreach (var relay in relays.Values) relay.Socket.Dispose();
        relays.Clear();
        if (lan != null)
        {
            using var quick = new CancellationTokenSource(TimeSpan.FromSeconds(1));
            try { await lan.StopAsync(quick.Token); } catch (OperationCanceledException) { }
            await lan.DisposeAsync();
            lan = null;
        }
        certificate?.Dispose();
        certificate = null;
        Address = null;
        Until = null;
    }

    public void Allow(string ip)
    {
        settings.Allow(ip);
        Waiting.TryRemove(ip, out _);
        Changed?.Invoke();
    }

    /// Takes a device off the list; its open connections end with the next restart of the gateway.
    public void Forget(string ip)
    {
        settings.Forget(ip);
        foreach (var (end, relay) in relays)
            if (end.Address.ToString() == ip && relays.TryRemove(end, out _)) relay.Socket.Dispose();
        Changed?.Invoke();
    }

    bool Admitted(IPAddress address)
    {
        var ip = address.ToString();
        if (settings.Allowed.Contains(ip)) return true;
        Interlocked.Increment(ref Blocked);
        if (Waiting.Count < 50 || Waiting.ContainsKey(ip))
        {
            var fresh = !Waiting.ContainsKey(ip);
            Waiting.AddOrUpdate(ip, new Pending(ip, 1, DateTime.Now), (_, p) => p with { Tries = p.Tries + 1, LastSeen = DateTime.Now });
            if (fresh) Changed?.Invoke();
        }
        return false;
    }

    WebApplication Build(IPAddress address, int port, bool checkDevice)
    {
        var builder = WebApplication.CreateSlimBuilder();
        builder.Logging.ClearProviders();
        builder.WebHost.UseKestrelHttpsConfiguration();
        builder.WebHost.ConfigureKestrel(k =>
        {
            // Other devices get HTTPS only. The loopback listener is reached through adb, which is its own tunnel.
            k.Listen(address, port, o => { if (checkDevice) o.UseHttps(certificate!); });
            k.Limits.MaxRequestBodySize = 4096;
            k.Limits.MaxConcurrentConnections = 64;
        });
        var app = builder.Build();
        app.UseWebSockets();
        app.Run(context => Serve(context, checkDevice));
        return app;
    }

    async Task Serve(HttpContext context, bool checkDevice)
    {
        var from = context.Connection.RemoteIpAddress!;
        if (checkDevice && !Admitted(from)) { context.Response.StatusCode = 403; return; }
        Interlocked.Increment(ref Requests);
        var path = context.Request.Path.Value ?? "";
        var get = HttpMethods.IsGet(context.Request.Method);
        var login = path == "/game/api/login" && HttpMethods.IsPost(context.Request.Method);
        try
        {
            if (path == "/game/ws" && context.WebSockets.IsWebSocketRequest) await Tunnel(context);
            else if (login && TooMany(from.ToString())) context.Response.StatusCode = 429;
            else if (login || (get && (path == "/game/api/items" || Thumb.IsMatch(path)))) await Forward(context, path);
            else context.Response.StatusCode = 404;
        }
        catch (Exception e) when (e is HttpRequestException or WebSocketException or TaskCanceledException)
        {
            if (!context.Response.HasStarted) context.Response.StatusCode = 502;
        }
    }

    bool TooMany(string ip)
    {
        var tries = logins.GetOrAdd(ip, _ => new List<DateTime>());
        lock (tries)
        {
            tries.RemoveAll(t => t < DateTime.Now.AddMinutes(-1));
            if (tries.Count >= 10) return true;
            tries.Add(DateTime.Now);
            return false;
        }
    }

    async Task Forward(HttpContext context, string path)
    {
        using var request = new HttpRequestMessage(new HttpMethod(context.Request.Method),
            $"http://{Upstream}{path}{context.Request.QueryString}");
        if (HttpMethods.IsPost(context.Request.Method))
        {
            var body = new MemoryStream();
            await context.Request.Body.CopyToAsync(body, context.RequestAborted);
            Interlocked.Add(ref BytesIn, body.Length);
            request.Content = new ByteArrayContent(body.ToArray());
            if (context.Request.ContentType is { } type) request.Content.Headers.TryAddWithoutValidation("Content-Type", type);
        }
        using var answer = await http.SendAsync(request, context.RequestAborted);
        var bytes = await answer.Content.ReadAsByteArrayAsync(context.RequestAborted);
        context.Response.StatusCode = (int)answer.StatusCode;
        context.Response.ContentType = answer.Content.Headers.ContentType?.ToString();
        context.Response.ContentLength = bytes.Length;
        Interlocked.Add(ref BytesOut, bytes.Length);
        await context.Response.Body.WriteAsync(bytes, context.RequestAborted);
    }

    async Task Tunnel(HttpContext context)
    {
        using var server = new ClientWebSocket();
        await server.ConnectAsync(new Uri($"ws://{Upstream}/game/ws"), context.RequestAborted);
        using var device = await context.WebSockets.AcceptWebSocketAsync();
        using var end = CancellationTokenSource.CreateLinkedTokenSource(context.RequestAborted);
        Interlocked.Increment(ref sockets);
        try
        {
            await Task.WhenAny(Copy(device, server, true, end.Token), Copy(server, device, false, end.Token));
        }
        finally
        {
            end.Cancel();
            Interlocked.Decrement(ref sockets);
        }
    }

    async Task Copy(WebSocket from, WebSocket to, bool inbound, CancellationToken stop)
    {
        var buffer = new byte[16 * 1024];
        try
        {
            while (true)
            {
                var got = await from.ReceiveAsync(buffer.AsMemory(), stop);
                if (got.MessageType == WebSocketMessageType.Close) return;
                if (inbound) Interlocked.Add(ref BytesIn, got.Count); else Interlocked.Add(ref BytesOut, got.Count);
                await to.SendAsync(buffer.AsMemory(0, got.Count), got.MessageType, got.EndOfMessage, stop);
            }
        }
        catch (Exception e) when (e is WebSocketException or OperationCanceledException) { }
    }

    /// Windows reports a closed peer as an error on the next receive; a relay must ignore that.
    static void IgnoreResets(Socket socket) => socket.IOControl(unchecked((int)0x9800000C), new byte[4], null);

    async Task PumpDevices(Socket front, CancellationToken stop)
    {
        var buffer = new byte[2048];
        var any = new IPEndPoint(IPAddress.Any, 0);
        while (!stop.IsCancellationRequested)
        {
            try
            {
                var got = await front.ReceiveFromAsync(buffer, SocketFlags.None, any, stop);
                var device = (IPEndPoint)got.RemoteEndPoint;
                if (!Admitted(device.Address)) continue;
                if (!relays.TryGetValue(device, out var relay))
                {
                    if (relays.Count >= 64 || relays.Keys.Count(k => k.Address.Equals(device.Address)) >= 8) continue;
                    var socket = new Socket(AddressFamily.InterNetwork, SocketType.Dgram, ProtocolType.Udp);
                    IgnoreResets(socket);
                    socket.Connect(IPAddress.Loopback, UdpPort);
                    relay = relays[device] = new Relay(socket);
                    _ = PumpServer(front, device, relay, stop);
                }
                relay.Seen = Environment.TickCount64;
                Interlocked.Add(ref BytesIn, got.ReceivedBytes);
                await relay.Socket.SendAsync(buffer.AsMemory(0, got.ReceivedBytes), SocketFlags.None, stop);
            }
            catch (Exception e) when (e is OperationCanceledException or ObjectDisposedException) { return; }
            catch (SocketException) { }
        }
    }

    async Task PumpServer(Socket front, IPEndPoint device, Relay relay, CancellationToken stop)
    {
        var buffer = new byte[2048];
        try
        {
            while (!stop.IsCancellationRequested)
            {
                var count = await relay.Socket.ReceiveAsync(buffer.AsMemory(), SocketFlags.None, stop);
                Interlocked.Add(ref BytesOut, count);
                await front.SendToAsync(buffer.AsMemory(0, count), SocketFlags.None, device, stop);
            }
        }
        catch (Exception e) when (e is OperationCanceledException or ObjectDisposedException or SocketException) { }
    }

    async Task DropIdle(CancellationToken stop)
    {
        try
        {
            while (true)
            {
                await Task.Delay(10_000, stop);
                foreach (var (end, relay) in relays)
                    if (Environment.TickCount64 - relay.Seen > 60_000 && relays.TryRemove(end, out _)) relay.Socket.Dispose();
            }
        }
        catch (OperationCanceledException) { }
    }
}
