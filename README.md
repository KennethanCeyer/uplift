<p align="center">
  <img src="./docs/assets/logo_dark.svg#gh-dark-mode-only" width="72" alt="uplift icon" />
  <img src="./docs/assets/logo_light.svg#gh-light-mode-only" width="72" alt="uplift icon" />
</p>

<h1 align="center">uplift</h1>

<p align="center">
  A fast, native web framework for <a href="https://uplang.dev">up</a> with HTTPS/TLS, REST, OpenAPI 3.1, WebSockets, SSE, OAuth 2.0, and MCP.
</p>

<p align="center">
  <a href="https://github.com/KennethanCeyer/uplift/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/KennethanCeyer/uplift/ci.yml?branch=main&style=flat&label=CI&labelColor=222222" alt="CI" /></a>
  <a href="https://github.com/KennethanCeyer/uplift/releases"><img src="https://img.shields.io/github/v/release/KennethanCeyer/uplift?style=flat&label=release&labelColor=222222&color=555555" alt="Release" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/github/license/KennethanCeyer/uplift?style=flat&label=license&labelColor=222222&color=555555" alt="License" /></a>
  <a href="https://uplift.uplang.dev"><img src="https://img.shields.io/badge/docs-uplift.uplang.dev-555555?style=flat&labelColor=222222" alt="Docs" /></a>
</p>

<p align="center">
  <img src="./docs/assets/demo_dark.svg#gh-dark-mode-only" width="800" alt="uplift terminal demo" />
  <img src="./docs/assets/demo_light.svg#gh-light-mode-only" width="800" alt="uplift terminal demo" />
</p>

`uplift` compiles web APIs, static/SPA hosts, real-time WebSocket/SSE services, and MCP servers into single native binaries using ~5 to 12 MB of memory with no garbage collector pauses. Native TLS 1.2/1.3, CORS, CSRF, gzip/deflate compression, cookies, multipart uploads, JWT/OAuth 2.0, and interactive OpenAPI 3.1 docs are built in.

## Install

### Add to an `up` project (`upkg`)

```bash
up pkg add uplift
```

Or declare the `up` toolchain and dependency in `upkg.toml` and run `up pkg install`:

```toml
[toolchain]
up = "0.3.0"

[dependencies]
uplift = "^0.1.0"
```

### Install the standalone `uplift` CLI

Download the SHA-256 verified prebuilt release binary (with automatic source fallback if needed):

```bash
curl -fsSL https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | sh
```

Start a static server or local stdio MCP server immediately:

```bash
uplift serve --host 127.0.0.1 --port 8080 --workers 4 --static ./public
uplift mcp
```

<details>
<summary>Other install options (wget, pin version, build from source)</summary>

With `wget` or a pinned release:

```bash
wget -qO- https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | sh
curl -fsSL https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | UPLIFT_VERSION=v0.1.0 sh
```

Build manually from source with standalone `up v0.3.0` (no external C/Zig compiler required):

```bash
curl -fsSL https://raw.githubusercontent.com/KennethanCeyer/up/v0.3.0/install.sh | UP_VERSION=0.3.0 sh
git clone https://github.com/KennethanCeyer/uplift.git
cd uplift
up build -O3 -o ~/.local/bin/uplift src/main.up
```

</details>

## Quick Start

Declare routes, middleware, and OpenAPI metadata on classes and methods, then run with `up run main.up`:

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

@route.group("/api/v1/tasks", tag = "tasks")
@middleware("auth")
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

Open `http://127.0.0.1:8080/docs` for the built-in Light/Dark OpenAPI 3.1 explorer with OAuth/Bearer authorization and live Try-It-Out requests:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/openapi_docs_dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./docs/assets/openapi_docs_light.png">
    <img src="./docs/assets/openapi_docs_light.png" alt="uplift interactive OpenAPI 3.1.0 API explorer" width="800">
  </picture>
</p>

## Highlights

- **Real-time WebSockets & SSE:** Built-in `WsHub` rooms (`unicast`, `broadcast`, `roomcast`, `multicast`), `SseBroker` pub/sub with `Last-Event-ID` replay, and deterministic `with`/`out` cleanup ([guide](./docs/guides/sse_and_sockets.md)).
- **HTTPS, Security & Uploads:** Native TLS 1.2/1.3 with ALPN (`h2`/`http/1.1`), mTLS, CORS, CSRF, rate limiting, signed cookies, `multipart/form-data`, and gzip/deflate compression ([guide](./docs/guides/https_and_tls.md)).
- **Auth & MCP built in:** HS256 JWT, OAuth 2.0 (Client Credentials, PKCE `S256`, refresh rotation), and native Streamable HTTP (`POST /mcp`) + stdio (`uplift mcp`) MCP `2025-03-26` ([auth](./docs/guides/auth_and_oauth.md), [MCP](./docs/guides/mcp.md)).

## Benchmarks

Measured on an isolated ephemeral **GCP `n2-standard-8` (Intel Ice Lake Xeon @ 2.60 GHz, 8 vCPU, 31.3 GiB RAM, Ubuntu 24.04.5 LTS, OS page caches dropped; [run 50118969076](https://github.com/KennethanCeyer/up/actions/runs/50118969076))** — 4 workers each in Release mode, 1 warmup + median of 5 zero-error trials over `127.0.0.1` loopback across REST, 64 KiB static files, SSE, and WebSocket echo. `uplift` ranks **#1 across all 4 workloads** in throughput, average latency, and memory footprint (`6.6–7.4 MB` flat RSS; full methodology and raw tables in [docs/BENCHMARKS.md](./docs/BENCHMARKS.md) and [benchmarks/](./benchmarks/README.md)):

![Throughput (RPS)](./docs/assets/bench_throughput_dark.svg#gh-dark-mode-only)
![Throughput (RPS)](./docs/assets/bench_throughput_light.svg#gh-light-mode-only)

![Peak Memory](./docs/assets/bench_memory_dark.svg#gh-dark-mode-only)
![Peak Memory](./docs/assets/bench_memory_light.svg#gh-light-mode-only)

<details>
<summary>Additional latency and execution-time charts</summary>

![Request Latency](./docs/assets/bench_latency_dark.svg#gh-dark-mode-only)
![Request Latency](./docs/assets/bench_latency_light.svg#gh-light-mode-only)

![Execution Time](./docs/assets/bench_time_dark.svg#gh-dark-mode-only)
![Execution Time](./docs/assets/bench_time_light.svg#gh-light-mode-only)

</details>

## Documentation

| Guide | What it covers |
| --- | --- |
| [Getting Started](./docs/GETTING_STARTED.md) | Launch your first HTTPS, JSON, WebSocket, and SSE app |
| [HTTPS, TLS & Proxies](./docs/guides/https_and_tls.md) | Native TLS 1.2/1.3, mTLS, `308` redirect, and nginx/Caddy proxy setup |
| [CORS, CSRF & Security](./docs/guides/cors_and_security.md) | Multi-origin CORS, CSP/HSTS headers, CSRF, and rate limiting |
| [Cookies, Uploads & Compression](./docs/guides/forms_cookies_compression.md) | Signed cookies, multipart uploads, gzip/deflate, and `/healthz` |
| [MVC, Interceptors & OpenAPI](./docs/guides/mvc_and_openapi.md) | `@route.group`, `@middleware`, `@interceptor`, `/openapi.json`, and `/docs` |
| [WebSockets & SSE](./docs/guides/sse_and_sockets.md) | Rooms, cast modes, `recv`/`epoll` loops, and SSE topics |
| [Auth (JWT & OAuth 2.0)](./docs/guides/auth_and_oauth.md) | HS256 JWT, PKCE, refresh rotation, and token revocation |
| [MCP Server](./docs/guides/mcp.md) | Streamable HTTP (`POST /mcp`) and stdio (`uplift mcp`) |
| [Static Files, Workers & Testing](./docs/guides/zero_copy_files.md) | `sendfile(2)` SPA hosting, graceful shutdown, `TestApp`, and mocking |
| [Examples & API Reference](./docs/REFERENCE.md) | [12 runnable examples](./examples/README.md) and complete module reference |

## License

Released under the [Apache License 2.0](./LICENSE).
