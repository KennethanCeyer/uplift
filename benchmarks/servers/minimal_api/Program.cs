using System.Net.WebSockets;
using System.Text;
using Microsoft.Extensions.FileProviders;

var builder = WebApplication.CreateBuilder(args);
builder.Logging.ClearProviders();

var port = Environment.GetEnvironmentVariable("BENCH_PORT") ?? "18087";
var staticDir = Environment.GetEnvironmentVariable("BENCH_STATIC_DIR") ?? "";
builder.WebHost.UseUrls($"http://127.0.0.1:{port}");

var app = builder.Build();
app.UseWebSockets();

if (!string.IsNullOrEmpty(staticDir) && Directory.Exists(staticDir))
{
    app.UseStaticFiles(new StaticFileOptions
    {
        FileProvider = new PhysicalFileProvider(staticDir),
        RequestPath = "/static"
    });
}

app.MapGet("/health", () => Results.Text("{\"status\":\"ok\",\"server\":\"minimal_api\"}", "application/json; charset=utf-8"));
app.MapGet("/api/json", () => Results.Text("{\"message\":\"Hello from minimal_api\",\"framework\":\"minimal_api\",\"zeroCopy\":true}", "application/json; charset=utf-8"));
app.MapGet("/api/users/{id}", (string id, string? format) =>
{
    var fmt = string.IsNullOrEmpty(format) ? "full" : format;
    return Results.Text($"{{\"id\":\"{id}\",\"name\":\"user-{id}\",\"format\":\"{fmt}\",\"ok\":true}}", "application/json; charset=utf-8");
});

app.MapGet("/events", async (HttpContext ctx) =>
{
    var count = 10;
    if (ctx.Request.Query.TryGetValue("count", out var cv) && int.TryParse(cv, out var parsed) && parsed > 0 && parsed <= 10000)
        count = parsed;
    ctx.Response.Headers["Content-Type"] = "text/event-stream";
    ctx.Response.Headers["Cache-Control"] = "no-cache";
    for (int i = 1; i <= count; i++)
    {
        var frame = $"id: {i}\nevent: tick\ndata: {{\"seq\":{i},\"topic\":\"tick\"}}\n\n";
        await ctx.Response.WriteAsync(frame, ctx.RequestAborted);
        await ctx.Response.Body.FlushAsync(ctx.RequestAborted);
    }
});

app.Map("/ws", async (HttpContext ctx) =>
{
    if (!ctx.WebSockets.IsWebSocketRequest)
    {
        ctx.Response.StatusCode = 400;
        return;
    }
    using var ws = await ctx.WebSockets.AcceptWebSocketAsync();
    var buf = new byte[4096];
    while (ws.State == WebSocketState.Open)
    {
        var res = await ws.ReceiveAsync(buf, ctx.RequestAborted);
        if (res.MessageType == WebSocketMessageType.Close)
        {
            await ws.CloseAsync(WebSocketCloseStatus.NormalClosure, "", ctx.RequestAborted);
            break;
        }
        await ws.SendAsync(new ArraySegment<byte>(buf, 0, res.Count), res.MessageType, res.EndOfMessage, ctx.RequestAborted);
    }
});

app.Run();
