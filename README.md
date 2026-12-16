<p align="center">
  <img src="./docs/assets/logo_dark.svg#gh-dark-mode-only" width="420" alt="uplift logo" />
  <img src="./docs/assets/logo_light.svg#gh-light-mode-only" width="420" alt="uplift logo" />
</p>

<p align="center">
  A lightweight, fast web framework for <a href="https://github.com/KennethanCeyer/up"><strong>up</strong></a>.
</p>

<p align="center">
  <a href="https://github.com/KennethanCeyer/uplift/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/KennethanCeyer/uplift/ci.yml?branch=main&style=flat&label=CI&labelColor=222222" alt="CI" /></a>
  <a href="https://github.com/KennethanCeyer/uplift/releases"><img src="https://img.shields.io/github/v/release/KennethanCeyer/uplift?style=flat&label=release&labelColor=222222&color=555555" alt="Release" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/github/license/KennethanCeyer/uplift?style=flat&label=license&labelColor=222222&color=555555" alt="License" /></a>
  <a href="https://github.com/KennethanCeyer/up"><img src="https://img.shields.io/badge/built%20with-up-555555?style=flat&labelColor=222222" alt="Built with up" /></a>
</p>

<p align="center">
  <img src="./docs/assets/demo_dark.svg#gh-dark-mode-only" width="820" alt="uplift terminal demo" />
  <img src="./docs/assets/demo_light.svg#gh-light-mode-only" width="820" alt="uplift terminal demo" />
</p>

`uplift` gives web developers native TLS 1.2/1.3 HTTPS with ALPN (`h2` & `http/1.1`), RFC-compliant CORS & CSRF protection, pure-`up` gzip/deflate compression, cookies & signed cookies, `multipart/form-data` uploads, REST routing, middleware, interactive [OpenAPI 3.1.0](https://github.com/OAI/OpenAPI-Specification) docs, WebSocket rooms and casts, Server-Sent Events (SSE) streams, static/SPA file serving, HS256 JWT and OAuth 2.0 auth, a built-in [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server, and a zero-socket test harness in a single native binary with around 5 to 12 MB of memory and no garbage collector pauses.

## Install

### 1. Install the `uplift` CLI (`v0.1.0`)

Download the prebuilt binary onto your `PATH` in one command:

```bash
curl -fsSL https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | sh
```

With `wget`:

```bash
wget -qO- https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | sh
```

To pin a release or change the install directory, set `UPLIFT_VERSION` or `UPLIFT_INSTALL_DIR` (for example `UPLIFT_VERSION=v0.1.0`). Once installed, start a local server immediately:

```bash
uplift serve --host 127.0.0.1 --port 8080 --workers 4 --static ./public
```

### 2. Add `uplift` to an `up` Web App

Inside your `up` project, install `uplift` with `up pkg`:

```bash
up pkg add uplift github.com/KennethanCeyer/uplift@v0.1.0
up pkg install
```

This pins `uplift` in `upkg.toml` and records the resolved revision in `up.lock`:

```toml
[dependencies]
uplift = "github.com/KennethanCeyer/uplift@v0.1.0"
```

Import framework modules under the `uplift.` prefix (such as `uplift.app.app`, `uplift.protocol.socket`, and `uplift.protocol.sse`) and run your app directly with `up run main.up`.

## Build Your First API

Declare route groups, middleware, and OpenAPI metadata directly on classes and methods. `uplift` wires routes at compile time and serves an interactive API explorer at `/docs`:

```up
import UpliftApp from uplift.app.app
import Context from uplift.app.context

@middleware("auth")
func requireToken(c: Context) -> nil {
    if c.header("x-api-token") == "" {
        c.abort(401, "{\"error\":\"unauthorized\"}")
        return
    }
    c.setLocal("caller", c.header("x-api-token"))
}

@interceptor("envelope")
class ResponseEnvelope {
    func after(c: Context) -> nil {
        if !c.written && !c.aborted && c.statusCode() >= 200 && c.statusCode() < 300 {
            c.json("{\"ok\":true,\"data\":" + c.responseBody() + "}")
        }
    }
    func onError(c: Context) -> nil {
        c.clearError().status(500).json("{\"ok\":false,\"error\":\"" + c.error() + "\"}")
    }
}

@route.group("/api/v1", tag = "api")
@middleware("auth")
@intercept("envelope")
class ApiV1Group {}

@route.group("/tasks", parent = ApiV1Group, tag = "tasks")
class TasksRoutes {
    @get("/:id")
    @apiSummary("Get task by ID")
    func getOne(c: Context) -> nil {
        c.json("{\"id\":\"" + c.param("id") + "\",\"caller\":\"" + c.local("caller", "") + "\"}")
    }
}

func main() {
    UpliftApp()
        .workers(4)
        .useCors("*")
        .useOpenApi("/openapi.json", "/docs")
        .listen("127.0.0.1", 8080)
}
```

Start the server and open `http://127.0.0.1:8080/docs` in your browser to inspect schemas, authorize with OAuth 2.0 or Bearer JWT tokens, and send live requests:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/openapi_docs_dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./docs/assets/openapi_docs_light.png">
    <img src="./docs/assets/openapi_docs_light.png" alt="uplift interactive OpenAPI 3.1.0 API explorer with Authorize and live Try-It-Out execution" width="820">
  </picture>
</p>

The `/docs` explorer adapts automatically to light and dark mode (with a manual theme toggle) and renders sidebar route search, editable path, query, header, and JSON body inputs, copyable `cURL` snippets, latency metrics, and JSON Schema 2020-12 tables.

## Real-Time WebSockets and SSE

`uplift` ships with room management, targeted casts (`unicast`, `broadcast`, `broadcastExcept`, `roomcast`, `roomcastExcept`, `multicast`, and `multicastRooms`), structured JSON/Map/list payloads, and deterministic `with` and `out {}` cleanup so connections and room memberships never leak:

```up
import WsHub, wsAccept from uplift.protocol.socket

func handleChat(hub: WsHub, clientFd: int, wsKey: str, userId: str) -> nil {
    wsOpt = wsAccept(userId, clientFd, wsKey)
    if wsOpt == nil { return }

    with hub.openSession(wsOpt.expect("ws"), "lobby") as sess {
        sess.roomcastOthers("lobby", "{\"event\":\"join\",\"user\":\"" + userId + "\"}")
        out {
            hub.roomcastExceptEvent("lobby", userId, "leave", "{\"user\":\"" + userId + "\"}")
        }

        while sess.isOpen() {
            msg = sess.recv()
            if msg == nil { break }
            m = msg.expect("message")
            if m.jsonStr("action") == "join" {
                sess.join(m.jsonStr("room"))
            } else {
                sess.roomcastOthers("lobby", m.data)
            }
        }
    }
}
```

For server-to-browser streams, `openSseStream` and `SseBroker` handle `text/event-stream` headers, structured JSON/Map events, topic pub/sub, keep-alive heartbeats, and `Last-Event-ID` reconnection replay. See [WebSockets, SSE, and Sockets](./docs/guides/sse_and_sockets.md) for full recipes covering every cast mode, receive loop pattern, and SSE topic stream.

## Auth, OAuth 2.0, and MCP Out of the Box

Test the built-in HS256 JWT, OAuth 2.0 Client Credentials, and Streamable HTTP MCP `2025-03-26` endpoints directly against a running server:

```bash
# Acquire an HS256 JWT access token and call a protected route
TOKEN=$(curl -s -X POST http://127.0.0.1:8080/oauth/token \
  -d "grant_type=client_credentials&client_id=uplift-demo&client_secret=uplift-secret&scope=read%20write%20mcp" \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
curl -s http://127.0.0.1:8080/api/me -H "Authorization: Bearer $TOKEN"

# Query the built-in Streamable HTTP MCP server
curl -s -X POST http://127.0.0.1:8080/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

# Or run the stdio MCP server for local AI coding agents
uplift mcp
```

See [Auth: JWT & OAuth 2.0](./docs/guides/auth_and_oauth.md) and [MCP Server](./docs/guides/mcp.md) to configure custom providers, PKCE `S256`, refresh rotation, and custom MCP tools.

## Guides and Reference

| Guide | What you will build |
| --- | --- |
| [Getting Started](./docs/GETTING_STARTED.md) | Install `uplift` and launch your first HTTPS, JSON, WebSocket, and SSE app |
| [HTTPS, Native TLS 1.2/1.3 & Reverse Proxies](./docs/guides/https_and_tls.md) | Native TLS 1.2/1.3, ALPN `h2`/`http/1.1`, mTLS, HTTP->HTTPS `308` redirect, and nginx/Caddy proxy setup |
| [CORS, Security Headers, CSRF & Rate Limiting](./docs/guides/cors_and_security.md) | Multi-origin & wildcard subdomain CORS, credentials, CSP/HSTS/COOP, double-submit CSRF, and rate limiting |
| [Cookies, Forms, Uploads & Compression](./docs/guides/forms_cookies_compression.md) | Signed cookies, URL-encoded forms, `multipart/form-data` uploads, gzip/deflate compression, RFC 9457 errors, and `/healthz` |
| [MVC, Interceptors & OpenAPI 3.1](./docs/guides/mvc_and_openapi.md) | Declarative `@route.group`, unified `@middleware`, `@interceptor`/`@intercept`, `/openapi.json`, and `/docs` |
| [WebSockets, SSE, and Sockets](./docs/guides/sse_and_sockets.md) | Cast modes, `join`/`leave` rooms, structured payloads, `recv`/`epoll` loops, and SSE topics |
| [Routing & Middleware](./docs/guides/routing_and_middleware.md) | Full request pipeline, dynamic route parameters, CORS, rate limiting, and middleware pipelines |
| [Auth: JWT & OAuth 2.0](./docs/guides/auth_and_oauth.md) | HS256 JWT, Client Credentials, PKCE `S256`, refresh rotation, introspection, and revocation |
| [MCP Server](./docs/guides/mcp.md) | Native MCP `2025-03-26` over Streamable HTTP (`POST /mcp`) and stdio (`uplift mcp`) |
| [Static Files & SPA Hosting](./docs/guides/zero_copy_files.md) | Kernel `sendfile(2)`, SPA fallback failover, ETag `304`, Range `206`, and path traversal protection |
| [Cancellation & Shutdown](./docs/guides/cancellation.md) | Scoped `with` timeouts, `out {}` request tracking, disconnect probes, and graceful drain |
| [Workers & Scaling](./docs/guides/async_and_workers.md) | Multi-worker `upflow` tuning, round-robin dispatch, and telemetry |
| [Testing & Mocking](./docs/guides/testing.md) | Zero-socket `TestApp`, live `TestClient`, `MockResponse`, and `up` `Mock` handles |
| [Examples (12 Runnable Programs)](./examples/README.md) | Runnable HTTPS, CORS/CSRF, uploads/compression, JWT/OAuth2, REST, static, SSE, WebSocket, and production microservice examples |
| [API Reference (Single File)](./docs/REFERENCE.md) | Complete reference for every `uplift` module and symbol |
| [API Reference (Per Module)](./docs/api/INDEX.md) | Module-by-module reference index (`app`, `protocol`, `middleware`, `security`, `mcp`, `testing`) |
| [`up` Language & Stdlib Reference](https://github.com/KennethanCeyer/up/blob/main/docs/REFERENCE.md) | Reference for `up` built-ins, `with`, `out`, `up pkg`, `mock`, and `asyncio` |

## Benchmarks

> [!NOTE]
> **Benchmarking environment and caveats:** The measurements below were collected on a shared local development machine (**AMD Ryzen 9 3900X 12-Core / 24-Thread, 47 GiB RAM, Linux 5.15 WSL2**), not on a dedicated isolated bare-metal benchmark runner. All traffic runs over `127.0.0.1` loopback in plaintext HTTP/1.1, SSE, WebSocket, and raw TCP (no TLS termination or external database I/O) with the pure-`up` load driver co-located on the same host. Background OS activity and virtualization timer ticks can introduce variance, particularly in tail latency (`p99`). Sub-second scenarios record the fastest zero-error run out of 3 consecutive trials across all servers. Because `nginx` has no application runtime for dynamic JSON, SSE, or WebSocket echo, it serves static fixtures for REST/SSE and its TCP `stream` module for sockets. Isolated bare-metal multi-host benchmarks will be published in a future update.

Servers compared (4 workers each, 0 errors across all scenarios): **uplift** (`up` LLVM 18 `-O3`, dual `epoll` I/O lanes per worker), **nginx** (C, `worker_processes 4`), **actix** (Rust `actix-web` release, `.workers(4)`), **fiber** (Go `gofiber/fiber` v2, `GOMAXPROCS=4`), **.NET Minimal API** (.NET 8 Kestrel release, `DOTNET_PROCESSOR_COUNT=4`), **express** (Node.js `cluster` + `ws`, 4 processes), **FastAPI** (Python `uvicorn --workers 4`), and **Rails** (Ruby `puma -w 4 -t 8:16`). All server sources and the pure-`up` driver ([bench_driver.up](./benchmarks/bench_driver.up)) are published in [benchmarks/README.md](./benchmarks/README.md).

- **REST API:** 10,000 Keep-Alive parameterized JSON requests (`GET /api/users/42?format=compact`, C=64).
- **File Serving:** 4,000 Keep-Alive transfers of a 64 KiB binary fixture from Linux tmpfs (`256 MiB` total, C=32).
- **SSE Streaming:** 1,000 `text/event-stream` responses of 10 events each (`GET /events?count=10`, C=32).
- **Socket:** 9,984 64-byte WebSocket echo round-trips (plus `uplift` raw TCP echo and `nginx` 4,000 TCP stream returns, C=32).

![Throughput (RPS)](./docs/assets/bench_throughput_dark.svg#gh-dark-mode-only)
![Throughput (RPS)](./docs/assets/bench_throughput_light.svg#gh-light-mode-only)

![Request Latency](./docs/assets/bench_latency_dark.svg#gh-dark-mode-only)
![Request Latency](./docs/assets/bench_latency_light.svg#gh-light-mode-only)

![Execution Time](./docs/assets/bench_time_dark.svg#gh-dark-mode-only)
![Execution Time](./docs/assets/bench_time_light.svg#gh-light-mode-only)

![Peak Memory](./docs/assets/bench_memory_dark.svg#gh-dark-mode-only)
![Peak Memory](./docs/assets/bench_memory_light.svg#gh-light-mode-only)

<details>
<summary><strong>REST API</strong> (10,000 Keep-Alive JSON requests, C=64)</summary>

| Server | Wall (ms) | Req/s | Avg Lat (us) | p50 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **104.38** | **95,801** | **641.1** | **93.0** | **4.68 -> 4.68 -> 4.68** | **0** |
| fiber | 176.71 | 56,589 | 1,016.6 | 173.4 | 8.81 -> 16.41 -> 16.41 | 0 |
| Minimal API | 252.97 | 39,531 | 1,605.2 | 1,508.0 | 66.16 -> 83.38 -> 86.57 | 0 |
| nginx | 291.69 | 34,283 | 1,765.2 | 397.1 | 14.93 -> 14.93 -> 14.93 | 0 |
| actix | 386.24 | 25,891 | 2,372.5 | 430.9 | 6.04 -> 6.04 -> 6.04 | 0 |
| express | 393.03 | 25,444 | 2,487.9 | 2,161.9 | 345.69 -> 407.32 -> 404.95 | 0 |
| Rails | 6,983.08 | 1,432 | 44,567.3 | 42,417.2 | 263.53 -> 271.06 -> 271.06 | 0 |
| FastAPI | 8,022.07 | 1,247 | 51,200.3 | 50,019.2 | 217.84 -> 218.79 -> 218.79 | 0 |

</details>

<details>
<summary><strong>File Serving</strong> (4,000 x 64 KiB static payload, C=32)</summary>

| Server | Wall (ms) | Req/s | Avg Lat (us) | p50 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **108.36** | **36,915** | **769.8** | **140.8** | **11.93 -> 11.93 -> 11.93** | **0** |
| nginx | 181.89 | 21,991 | 1,376.7 | 294.8 | 14.88 -> 14.88 -> 14.88 | 0 |
| Minimal API | 272.25 | 14,693 | 2,157.2 | 1,698.7 | 68.96 -> 84.70 -> 88.97 | 0 |
| actix | 396.68 | 10,084 | 3,039.9 | 809.6 | 9.20 -> 9.62 -> 9.62 | 0 |
| express | 615.47 | 6,499 | 4,891.3 | 4,619.9 | 346.44 -> 413.38 -> 407.24 | 0 |
| fiber | 687.28 | 5,820 | 4,561.6 | 157.4 | 10.95 -> 12.95 -> 12.95 | 0 |
| Rails | 1,772.83 | 2,256 | 14,136.2 | 12,983.1 | 265.79 -> 346.03 -> 346.28 | 0 |
| FastAPI | 2,516.03 | 1,590 | 19,987.2 | 11,615.4 | 218.09 -> 234.11 -> 234.11 | 0 |

</details>

<details>
<summary><strong>Server-Sent Events (SSE)</strong> (1,000 streams x 10 events, C=32)</summary>

| Server | Wall (ms) | Streams/s | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **26.82** | **37,288** | **303.7** | **538.4** | **6.55 -> 6.55 -> 6.55** | **0** |
| nginx (static) | 28.18 | 35,485 | 704.0 | 11,793.5 | 14.65 -> 14.65 -> 14.65 | 0 |
| actix | 36.93 | 27,076 | 1,066.9 | 13,384.2 | 5.95 -> 5.95 -> 5.95 | 0 |
| fiber | 66.40 | 15,061 | 1,557.4 | 29,978.0 | 18.00 -> 20.19 -> 20.19 | 0 |
| Minimal API | 81.82 | 12,221 | 2,442.9 | 10,207.6 | 65.95 -> 75.88 -> 79.15 | 0 |
| express | 164.89 | 6,065 | 5,110.7 | 13,475.5 | 335.49 -> 357.52 -> 358.38 | 0 |
| FastAPI | 350.49 | 2,853 | 11,000.8 | 35,032.1 | 218.34 -> 221.73 -> 221.73 | 0 |
| Rails | 824.26 | 1,213 | 26,064.7 | 52,409.0 | 261.90 -> 269.99 -> 269.99 | 0 |

</details>

<details>
<summary><strong>Socket</strong> (WebSocket 9,984 x 64B echo & Raw TCP, C=32)</summary>

| Server | Mode | Wall (ms) | Msg/s | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift (TCP)** | Raw TCP | **85.03** | **117,423** | **127.7** | **170.4** | **8.27 -> 8.27 -> 8.27** | **0** |
| **uplift (WS)** | WebSocket | **86.61** | **115,281** | **110.1** | **183.2** | **6.44 -> 6.44 -> 6.44** | **0** |
| fiber | WebSocket | 115.24 | 86,635 | 278.4 | 2,185.8 | 20.00 -> 20.43 -> 20.20 | 0 |
| Minimal API | WebSocket | 230.02 | 43,405 | 596.0 | 2,561.1 | 65.98 -> 72.47 -> 80.60 | 0 |
| actix | WebSocket | 292.27 | 34,160 | 604.1 | 12,090.9 | 5.88 -> 5.88 -> 5.88 | 0 |
| express | WebSocket | 342.78 | 29,127 | 884.1 | 3,104.7 | 340.31 -> 361.02 -> 361.70 | 0 |
| FastAPI | WebSocket | 394.19 | 25,328 | 872.0 | 1,754.7 | 217.71 -> 219.41 -> 219.41 | 0 |
| nginx | TCP stream | 166.57 | 24,015 | 1,266.9 | 32,887.5 | 14.96 -> 14.96 -> 14.96 | 0 |
| Rails | WebSocket | 717.35 | 13,918 | 1,865.6 | 5,643.1 | 262.35 -> 272.32 -> 272.80 | 0 |

</details>

Full methodology, architecture notes, and reproduction steps are in [docs/BENCHMARKS.md](./docs/BENCHMARKS.md) and [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md).

## Security and Deployment Notes

`uplift` supports native TLS 1.2/1.3 HTTPS termination directly via `.useTls(cert, key)` / `.useTlsConfig(...)` (or `uplift serve --tls-cert ... --tls-key ...`) with ALPN `h2` & `http/1.1` and optional mTLS. You can also deploy `uplift` behind a TLS-terminating reverse proxy such as nginx, Caddy, or Envoy by enabling `.useTrustProxy(true)` (see [HTTPS & TLS](./docs/guides/https_and_tls.md)).

Configure request body size limits (`maxBody`), explicit CORS allowlists (`CorsConfig`), security headers (`SecurityHeadersConfig`), CSRF protection (`useCsrf`), rate limits (`useRateLimit`), and `staticRoot` directories according to your deployment requirements.

## Code signing policy

Free code signing provided by [SignPath.io](https://signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).

- **Committers and reviewers**: [@KennethanCeyer](https://github.com/KennethanCeyer)
- **Approvers**: [@KennethanCeyer](https://github.com/KennethanCeyer)
- **Privacy policy**: This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it.

## License

`uplift` is released under the [Apache License 2.0](LICENSE).
