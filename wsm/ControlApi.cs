using System.Net;

namespace Wsm;

/// What the admin page's Network tab talks to. Listens on this PC only, and accepts a browser
/// request only from the admin page, so no other web site open here can drive it.
static class ControlApi
{
    public const int Port = 8097;
    static readonly string[] Hosts = { $"127.0.0.1:{Port}", $"localhost:{Port}" };
    static readonly string[] Origins = { "http://127.0.0.1:4215", "http://localhost:4215" };

    record Expose(string Ip, int Minutes);
    record Ip(string Address);
    record Pair(string Address, string Code);
    record Target(string Serial);
    record Reverse(string Serial, bool On);
    record Install(string Serial, string Apk);
    record ServerAction(bool Start);
    record Answer(bool Ok, string Message);

    public static async Task<WebApplication> Start(Gateway gateway, Adb adb, GameServer server, Settings settings, Certificates certificates)
    {
        var builder = WebApplication.CreateSlimBuilder();
        builder.Logging.ClearProviders();
        builder.WebHost.ConfigureKestrel(k => { k.Listen(IPAddress.Loopback, Port); k.Limits.MaxRequestBodySize = 4096; });
        var app = builder.Build();

        app.Use(async (context, next) =>
        {
            var request = context.Request;
            var origin = request.Headers.Origin.ToString();
            // The Host check stops a web site that points its own name at 127.0.0.1.
            if (!Hosts.Contains(request.Host.Value) || (origin != "" && !Origins.Contains(origin))) { context.Response.StatusCode = 403; return; }
            if (origin != "")
            {
                context.Response.Headers.AccessControlAllowOrigin = origin;
                context.Response.Headers.AccessControlAllowHeaders = "content-type, x-wsm";
                context.Response.Headers.Vary = "Origin";
            }
            if (HttpMethods.IsOptions(request.Method)) { context.Response.StatusCode = 204; return; }
            // A custom header forces the browser to ask permission first, which the check above refuses.
            if (HttpMethods.IsPost(request.Method) && request.Headers["X-WSM"] != "1") { context.Response.StatusCode = 403; return; }
            try { await next(); }
            catch (Exception e) when (e is ArgumentException or InvalidOperationException or IOException or System.Net.Sockets.SocketException)
            {
                context.Response.StatusCode = 400;
                await context.Response.WriteAsJsonAsync(new Answer(false, e.Message));
            }
        });

        app.MapGet("/api/status", async () => new
        {
            serverUp = await server.Up(),
            exposed = gateway.Exposed,
            address = gateway.Address,
            until = gateway.Until,
            httpPort = Gateway.HttpPort,
            certificateNote = certificates.Note,
            addresses = Gateway.LanAddresses(),
            allowed = settings.Allowed,
            waiting = gateway.Waiting.Values.OrderByDescending(p => p.LastSeen),
            stats = new
            {
                requests = Interlocked.Read(ref gateway.Requests),
                blocked = Interlocked.Read(ref gateway.Blocked),
                bytesIn = Interlocked.Read(ref gateway.BytesIn),
                bytesOut = Interlocked.Read(ref gateway.BytesOut),
                udpClients = gateway.UdpClients,
                tcpClients = gateway.Sockets,
            },
        });
        app.MapGet("/api/devices", async () => new
        {
            adb = await adb.Devices(),
            announced = await adb.Announced(),
            network = await Neighbours.On(gateway.Address ?? Gateway.LanAddresses().FirstOrDefault()),
            packages = adb.Packages(),
        });

        app.MapPost("/api/gateway/start", async (Expose e) =>
        {
            await gateway.Expose(e.Ip ?? "", e.Minutes);
            return new Answer(true, "Gateway open");
        });
        app.MapPost("/api/gateway/stop", async () => { await gateway.Stop(); return new Answer(true, "Gateway closed"); });
        app.MapPost("/api/allow", (Ip ip) => { gateway.Allow(Checked(ip.Address)); return new Answer(true, "Allowed"); });
        app.MapPost("/api/forget", (Ip ip) => { gateway.Forget(Checked(ip.Address)); return new Answer(true, "Removed"); });

        app.MapPost("/api/adb/pair", async (Pair p) => Reply(await adb.Pair(p.Address ?? "", p.Code ?? "")));
        app.MapPost("/api/adb/connect", async (Ip ip) => Reply(await adb.Connect(ip.Address ?? "")));
        app.MapPost("/api/adb/disconnect", async (Target t) => Reply(await adb.Disconnect(t.Serial ?? "")));
        app.MapPost("/api/adb/reverse", async (Reverse r) => Reply(await adb.Reverse(r.Serial ?? "", r.On)));
        app.MapPost("/api/adb/install", async (Install i) => Reply(await adb.Install(i.Serial ?? "", i.Apk ?? "")));
        app.MapPost("/api/adb/launch", async (Target t) => Reply(await adb.Launch(t.Serial ?? "")));
        app.MapPost("/api/server", async (ServerAction a) => Reply(await server.Set(a.Start)));

        await app.StartAsync();
        return app;
    }

    static Answer Reply((bool Ok, string Message) result) => new(result.Ok, result.Message);
    static string Checked(string? ip) => IPAddress.TryParse(ip, out var a) ? a.ToString() : throw new ArgumentException("Not an IP address");
}
