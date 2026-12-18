# Getting Started

This guide gets you from installation to a production-ready HTTPS, REST, WebSocket, and SSE web application in a few minutes.

## 1. Install `uplift`

### Option A: Use the CLI Server (No Compiler Required)

Install the prebuilt `v0.1.0` binary onto your `PATH`:

```bash
curl -fsSL https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | sh
```

Start a multi-worker HTTP server immediately:

```bash
uplift serve --host 127.0.0.1 --port 8080 --workers 4
```

Or launch directly with native TLS 1.2/1.3 HTTPS, CORS, gzip compression, and security headers:

```bash
uplift serve --host 127.0.0.1 --port 8443 --workers 4 \
  --tls-cert ./certs/fullchain.pem --tls-key ./certs/privkey.pem \
  --cors "https://app.example.com" --compress --security-headers --static ./public
```

Verify the running server from a second terminal:

```bash
curl -s http://127.0.0.1:8080/health
curl -s "http://127.0.0.1:8080/api/users/42?format=compact"
curl -N "http://127.0.0.1:8080/events?count=5"
```

Open `http://127.0.0.1:8080/docs` in your browser to explore and test endpoints in the built-in OpenAPI 3.1 console. Press `Ctrl+C` to drain active connections and shut down cleanly.

### Option B: Add `uplift` to Your `up` Web Project

Install the standalone `up v0.4.2` toolchain (self-contained with embedded LLVM 18 + LLD 18 — no external C or Zig toolchain required):

```bash
curl -fsSL https://raw.githubusercontent.com/KennethanCeyer/up/v0.4.2/install.sh | UP_VERSION=0.4.2 sh
```

Inside an `up` project directory (with `[toolchain] up = "0.4.2"` in `upkg.toml`), add `uplift` as a package dependency:

```bash
up pkg add uplift github.com/KennethanCeyer/uplift@v0.1.0
up pkg install
```

## 2. Create Your First Production Web App

Create `main.up` with a route group, production CORS, security headers, gzip compression, health probes, and automatic OpenAPI docs:

```up
import UpliftApp from uplift.app.app
import Context from uplift.app.context
import CorsConfig, SecurityHeadersConfig from uplift.middleware.web_security

@route.group("/api/v1/tasks", tag = "tasks")
class TasksController {
    @get("/")
    @apiSummary("List tasks")
    func list(c: Context) -> nil {
        c.json("{\"items\":[{\"id\":\"1\",\"title\":\"Ship HTTPS and CORS\"}]}")
    }

    @get("/:id")
    @apiSummary("Get task by ID")
    func getOne(c: Context) -> nil {
        id = c.param("id")
        if id == "0" {
            c.notFound("task 0 does not exist")
            return
        }
        c.json("{\"id\":\"" + id + "\",\"status\":\"open\"}")
    }
}

func main() {
    corsCfg = CorsConfig()
        .withOrigins(["https://app.example.com", "http://localhost:3000"])
        .withCredentials(true)
        .withExposedHeaders(["X-Request-Id"])

    secCfg = SecurityHeadersConfig()
        .withCsp("default-src 'self'")
        .withHsts(63072000, true, false)

    UpliftApp()
        .workers(4)
        .useCorsConfig(corsCfg)
        .useSecurityHeadersConfig(secCfg)
        .useCompression(256)
        .useRequestId()
        .useHealthChecks("/healthz", "/readyz")
        .useRateLimit(300, 60000)
        .useOpenApi("/openapi.json", "/docs")
        .listen("127.0.0.1", 8080)
}
```

Run your application directly with `up`:

```bash
up run main.up
```

To terminate HTTPS natively with TLS 1.2/1.3 and ALPN `h2`, add `.useTls("./certs/fullchain.pem", "./certs/privkey.pem")` before `.listen("0.0.0.0", 443)`.

## 3. Add Real-Time Features and Automatic Cleanup

Every socket, TLS session, cancellation token, and server in `uplift` implements `close()`, so you manage lifecycles with `with` and `out {}` rather than manual cleanup calls:

```up
import newHttpServer from uplift.runtime.server

func main() {
    with newHttpServer("127.0.0.1", 8080, 4) as srv {
        srv.config.staticRoot = "./public"
        srv.bind()
        srv.serveBlocking(true)
    }
}
```

## Where to Go Next

- Enable native HTTPS, TLS 1.3, ALPN `h2`, mTLS, and reverse proxies: [HTTPS & TLS](./guides/https_and_tls.md)
- Configure allowlist CORS, CSP/HSTS, CSRF, and rate limits: [CORS & Web Security](./guides/cors_and_security.md)
- Handle cookies, forms, multipart file uploads, compression, and RFC 9457 errors: [Cookies, Forms, Uploads & Compression](./guides/forms_cookies_compression.md)
- Build structured APIs and middleware: [Routing & Middleware](./guides/routing_and_middleware.md) and [MVC & OpenAPI 3.1](./guides/mvc_and_openapi.md)
- Add rooms, casts, and live streams: [WebSockets, SSE, and Sockets](./guides/sse_and_sockets.md)
- Secure routes with JWT and OAuth 2.0: [Auth: JWT & OAuth 2.0](./guides/auth_and_oauth.md)
- Expose MCP tools to AI agents: [MCP Server](./guides/mcp.md)
- Write fast route and socket tests: [Testing & Mocking](./guides/testing.md)
- Browse all 12 runnable examples: [examples/README.md](../examples/README.md)
- Look up any class or function: [API Reference](./REFERENCE.md)
