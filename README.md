<p align="center">
  <img src="./docs/assets/logo_dark.svg#gh-dark-mode-only" width="420" alt="uplift logo" />
  <img src="./docs/assets/logo_light.svg#gh-light-mode-only" width="420" alt="uplift logo" />
</p>

<p align="center">
  Zero-copy, multi-worker async web and socket server framework written in <a href="https://github.com/KennethanCeyer/up"><strong>up</strong></a>.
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

`uplift` compiles to a native [LLVM](https://github.com/llvm/llvm-project) 18 binary with no garbage collector and no C runtime wrapper. It combines [`up`](https://github.com/KennethanCeyer/up)'s [`SO_REUSEPORT`](https://man7.org/linux/man-pages/man7/socket.7.html) `upflow` workers, non-blocking `asyncio` event loops, [zero-copy](https://en.wikipedia.org/wiki/Zero-copy) `StrSpan` views, vectored [`writev2`](https://en.wikipedia.org/wiki/Vectored_I/O), kernel [`sendfile(2)`](https://man7.org/linux/man-pages/man2/sendfile.2.html), stackful `side` [SSE](https://en.wikipedia.org/wiki/Server-sent_events) [coroutines](https://en.wikipedia.org/wiki/Coroutine), declarative `@` annotation [MVC](https://en.wikipedia.org/wiki/Model%E2%80%93view%E2%80%93controller) controllers with an interactive [OpenAPI 3.1.0](https://github.com/OAI/OpenAPI-Specification) console, built-in HS256 JWT and OAuth 2.0 security, a native [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server, `upquery` introspection, and lock-free hierarchical cancellation.

## Guides

| Guide | What it covers |
| --- | --- |
| [Getting Started](./docs/GETTING_STARTED.md) | Building, configuring, and running your first `uplift` server |
| [MVC & OpenAPI 3.1](./docs/guides/mvc_and_openapi.md) | Declarative `@` annotation controllers, `@apiSecurity`, `/openapi.json`, and the interactive `/docs` console |
| [Auth: JWT & OAuth 2.0](./docs/guides/auth_and_oauth.md) | HS256 JWT signing/verification, Client Credentials, PKCE `S256`, refresh rotation, introspection, and revocation |
| [MCP Server](./docs/guides/mcp.md) | Native MCP `2025-03-26` server over Streamable HTTP (`POST /mcp`) and stdio (`uplift mcp`) |
| [Routing & Middleware](./docs/guides/routing_and_middleware.md) | Static and dynamic routes, [CORS](https://en.wikipedia.org/wiki/Cross-origin_resource_sharing), rate limiting, and middleware pipelines |
| [Asyncio & Workers](./docs/guides/async_and_workers.md) | `SO_REUSEPORT` multi-worker loops and `upflow` scheduling |
| [Zero-Copy Files](./docs/guides/zero_copy_files.md) | Kernel `sendfile(2)`, [ETag](https://en.wikipedia.org/wiki/HTTP_ETag) caching, Range requests, and traversal guards |
| [SSE & Sockets](./docs/guides/sse_and_sockets.md) | Stackful `side` SSE streaming, [WebSockets](https://en.wikipedia.org/wiki/WebSocket), and raw TCP/UDP sockets |
| [Cancellation](./docs/guides/cancellation.md) | Hierarchical deadlines, peer disconnect detection, and graceful drain |
| [Testing & Mocking](./docs/guides/testing.md) | Zero-socket `TestApp`, live `TestClient` (HTTP/OAuth/MCP/SSE/WS), `MockResponse`, and `up` `Mock` handles |
| [Architecture](./docs/ARCHITECTURE.md) | Internal protocol, event loop, and zero-copy buffer design |
| [Examples](./examples/README.md) | Runnable REST, static, SSE, WebSocket, and MVC examples |
| [API Reference (Single File)](./docs/REFERENCE.md) | Complete generated reference for every `uplift` module and symbol |
| [API Reference (Per Module)](./docs/api/INDEX.md) | Module-by-module Markdown reference index (`testing`, `security`, `mcp`, `mvc`, `runtime`, `protocol`) |
| [`up` Language & Stdlib Reference](https://github.com/KennethanCeyer/up/blob/main/docs/REFERENCE.md) | Reference for `up` built-ins, `mock`, `up pkg`, `asyncio`, `crypto`, and CLI commands |

## Installation

Install the `uplift` CLI binary in one command with `curl` or `wget` (requires `up` and `git`):

```bash
curl -fsSL https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | sh
```

With `wget`:

```bash
wget -qO- https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | sh
```

To customize the install directory or pin a release tag, set `UPLIFT_INSTALL_DIR` or `UPLIFT_REF` (for example `curl -fsSL https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | UPLIFT_REF=v0.1.0 sh`).

To use `uplift` as a library in an `up` project, add it with `up pkg` and fetch dependencies into `~/.up/pkg`:

```bash
up pkg add uplift github.com/KennethanCeyer/uplift
up pkg install
```

This adds `uplift` to `upkg.toml` (you can also pin a release tag with `@v0.1.0`) and writes resolved commit hashes to `up.lock`:

```toml
[dependencies]
uplift = "github.com/KennethanCeyer/uplift"
```

Then import modules under the `uplift.` prefix (for example `import UpliftApp from uplift.app.app` and `import Context from uplift.app.context`).

## Quick Start

```bash
# Build native release binary
up build -O3 -o uplift src/main.up

# Run 4 SO_REUSEPORT asyncio workers
./uplift serve --host 127.0.0.1 --port 8080 --workers 4 --static ./docs
```

```bash
curl -s http://127.0.0.1:8080/health
curl -s "http://127.0.0.1:8080/api/users/42?format=compact"
curl -s http://127.0.0.1:8080/openapi.json
curl -N "http://127.0.0.1:8080/events?count=5"
```

### Declarative Route Groups, Middleware, and OpenAPI 3.1.0

`uplift` discovers `@routeGroup` (including nested `parent = ...` inheritance), `@get`..`@delete`, `@middlewareDef`, `@middleware`, `@rateLimit`, and `@schemaField` annotations at compile time and dispatches handlers through an O(1) LLVM jump table with zero manual router wiring:

```up
import UpliftApp from app.app
import Context from app.context

@middlewareDef("auth")
func requireToken(c: Context) -> nil {
    if c.header("x-api-token") == "" {
        c.abort(401, "{\"error\":\"unauthorized\"}")
        return
    }
    c.setLocal("caller", c.header("x-api-token"))
}

@routeGroup("/api/v1", tag = "api")
@middleware("auth")
class ApiV1Group {}

@routeGroup("/tasks", parent = ApiV1Group, tag = "tasks")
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

See [examples/07_mvc_rest_openapi.up](./examples/07_mvc_rest_openapi.up) and [docs/guides/mvc_and_openapi.md](./docs/guides/mvc_and_openapi.md) for the complete runnable guide.

Once the server is running, open `http://127.0.0.1:8080/docs` in a browser to explore and test every endpoint in the built-in interactive OpenAPI 3.1.0 console:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/openapi_docs_dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./docs/assets/openapi_docs_light.png">
    <img src="./docs/assets/openapi_docs_light.png" alt="uplift interactive OpenAPI 3.1.0 API explorer with Authorize and live Try-It-Out execution" width="820">
  </picture>
</p>

The `/docs` explorer adapts automatically to browser light and dark mode (with a manual `Theme` toggle) and provides real-time sidebar filtering, one-click OAuth 2.0 token acquisition and Bearer JWT decoding in the `Authorize` drawer, editable Path/Query/Header and JSON Request Body inputs, live `Send Request` execution with latency and payload metrics, syntax-highlighted response bodies and headers, copyable `cURL` snippets, and interactive JSON Schema 2020-12 tables.

### Built-In JWT, OAuth 2.0, and MCP Support

`uplift` ships with RFC-compliant HS256 JWT (`src/security/jwt.up`), OAuth 2.0 (`src/security/oauth2.up`), and Model Context Protocol `2025-03-26` (`src/mcp/mcp.up`) servers ready out of the box:

```bash
# Acquire an HS256 JWT access token via OAuth 2.0 Client Credentials and call /api/me
TOKEN=$(curl -s -X POST http://127.0.0.1:8080/oauth/token \
  -d "grant_type=client_credentials&client_id=uplift-demo&client_secret=uplift-secret&scope=read%20write%20mcp" \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
curl -s http://127.0.0.1:8080/api/me -H "Authorization: Bearer $TOKEN"

# Call the Streamable HTTP MCP server at POST /mcp
curl -s -X POST http://127.0.0.1:8080/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

# Or run the stdio MCP server for local AI agents
./uplift mcp
```

See [docs/guides/auth_and_oauth.md](./docs/guides/auth_and_oauth.md) for PKCE `S256`, refresh token rotation, introspection, and revocation, and [docs/guides/mcp.md](./docs/guides/mcp.md) for custom MCP tools, resources, prompts, and client configuration.

## Benchmarks

Measured against [`nginx`](https://github.com/nginx/nginx), [`actix-web`](https://github.com/actix/actix-web), [`fiber`](https://github.com/gofiber/fiber), [`.NET Minimal API`](https://github.com/dotnet/aspnetcore), [`express`](https://github.com/expressjs/express), [`FastAPI`](https://github.com/fastapi/fastapi), and [`Rails`](https://github.com/rails/rails) (4 workers each, 0 errors across all scenarios) using a 100% pure-`up` toolchain ([bench_driver.up](./benchmarks/bench_driver.up), [run_benchmarks.up](./benchmarks/run_benchmarks.up), [generate_charts.up](./benchmarks/generate_charts.up)). All eight server source implementations are published in [benchmarks/README.md](./benchmarks/README.md).

![Execution Time](./docs/assets/bench_time_dark.svg#gh-dark-mode-only)
![Execution Time](./docs/assets/bench_time_light.svg#gh-light-mode-only)

![Request Latency](./docs/assets/bench_latency_dark.svg#gh-dark-mode-only)
![Request Latency](./docs/assets/bench_latency_light.svg#gh-light-mode-only)

![Throughput](./docs/assets/bench_throughput_dark.svg#gh-dark-mode-only)
![Throughput](./docs/assets/bench_throughput_light.svg#gh-light-mode-only)

![Peak Memory](./docs/assets/bench_memory_dark.svg#gh-dark-mode-only)
![Peak Memory](./docs/assets/bench_memory_light.svg#gh-light-mode-only)

<details>
<summary><strong>REST API</strong> (10,000 Keep-Alive JSON requests, C=64)</summary>

| Server | Wall (ms) | Req/s | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **55.53** | **180,085** | **340.4** | **975.1** | **2.96 -> 2.96 -> 2.96** | **0** |
| actix | 91.31 | 109,514 | 572.6 | 1,614.5 | 4.63 -> 6.02 -> 6.02 | 0 |
| fiber | 97.81 | 102,234 | 613.1 | 2,155.2 | 10.99 -> 14.94 -> 14.94 | 0 |
| nginx | 105.79 | 94,529 | 665.1 | 1,418.5 | 13.79 -> 14.73 -> 14.73 | 0 |
| Minimal API | 252.97 | 39,531 | 1,605.2 | 3,106.6 | 66.16 -> 83.38 -> 86.57 | 0 |
| express | 393.03 | 25,444 | 2,487.9 | 6,921.4 | 345.69 -> 407.32 -> 404.95 | 0 |
| Rails | 6,983.08 | 1,432 | 44,567.3 | 85,029.0 | 263.53 -> 271.06 -> 271.06 | 0 |
| FastAPI | 8,022.07 | 1,247 | 51,200.3 | 60,314.2 | 217.84 -> 218.79 -> 218.79 | 0 |

</details>

<details>
<summary><strong>File Serving</strong> (4,000 x 64 KiB static payload, C=32)</summary>

| Server | Wall (ms) | Req/s | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **50.49** | **79,224** | **388.0** | **1,393.3** | **2.96 -> 2.96 -> 2.96** | **0** |
| nginx | 65.94 | 60,663 | 512.8 | 1,319.8 | 13.88 -> 14.62 -> 14.62 | 0 |
| actix | 153.93 | 25,987 | 1,204.8 | 2,831.2 | 5.91 -> 7.43 -> 7.43 | 0 |
| Minimal API | 272.25 | 14,693 | 2,157.2 | 7,542.4 | 68.96 -> 84.70 -> 88.97 | 0 |
| express | 615.47 | 6,499 | 4,891.3 | 12,474.8 | 346.44 -> 413.38 -> 407.24 | 0 |
| fiber | 894.02 | 4,474 | 5,667.1 | 219,312.3 | 12.82 -> 14.82 -> 14.82 | 0 |
| Rails | 1,772.83 | 2,256 | 14,136.2 | 35,682.7 | 265.79 -> 346.03 -> 346.28 | 0 |
| FastAPI | 2,516.03 | 1,590 | 19,987.2 | 61,836.8 | 218.09 -> 234.11 -> 234.11 | 0 |

</details>

<details>
<summary><strong>Server-Sent Events (SSE)</strong> (1,000 streams x 10 events, C=32)</summary>

| Server | Wall (ms) | Streams/s | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| nginx (static) | 13.83 | 72,305 | 376.2 | 1,637.3 | 13.43 -> 14.86 -> 14.86 | 0 |
| **uplift** | **16.92** | **59,104** | **461.0** | **2,306.4** | **4.71 -> 4.71 -> 4.71** | **0** |
| actix | 17.58 | 56,896 | 479.0 | 2,482.6 | 8.06 -> 8.06 -> 8.06 | 0 |
| fiber | 33.82 | 29,570 | 1,008.0 | 2,545.5 | 10.66 -> 14.46 -> 14.46 | 0 |
| Minimal API | 81.82 | 12,221 | 2,442.9 | 10,207.6 | 65.95 -> 75.88 -> 79.15 | 0 |
| express | 164.89 | 6,065 | 5,110.7 | 13,475.5 | 335.49 -> 357.52 -> 358.38 | 0 |
| FastAPI | 350.49 | 2,853 | 11,000.8 | 35,032.1 | 218.34 -> 221.73 -> 221.73 | 0 |
| Rails | 824.26 | 1,213 | 26,064.7 | 52,409.0 | 261.90 -> 269.99 -> 269.99 | 0 |

</details>

<details>
<summary><strong>Socket</strong> (WebSocket 9,984 x 64B echo & Raw TCP, C=32)</summary>

| Server | Mode | Wall (ms) | Msg/s | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift (TCP)** | Raw TCP | **76.87** | **129,885** | **183.8** | **570.9** | **9.09 -> 9.09 -> 9.09** | **0** |
| **uplift (WS)** | WebSocket | **91.74** | **108,829** | **204.7** | **737.0** | **2.91 -> 2.91 -> 2.91** | **0** |
| fiber | WebSocket | 77.67 | 128,551 | 233.4 | 748.4 | 10.71 -> 16.47 -> 16.47 | 0 |
| actix | WebSocket | 79.15 | 126,142 | 222.1 | 625.1 | 5.94 -> 5.94 -> 5.94 | 0 |
| nginx | TCP stream | 42.97 | 93,084 | 292.9 | 1,310.4 | 13.37 -> 14.32 -> 14.32 | 0 |
| Minimal API | WebSocket | 230.02 | 43,405 | 596.0 | 2,561.1 | 65.98 -> 72.47 -> 80.60 | 0 |
| express | WebSocket | 342.78 | 29,127 | 884.1 | 3,104.7 | 340.31 -> 361.02 -> 361.70 | 0 |
| FastAPI | WebSocket | 394.19 | 25,328 | 872.0 | 1,754.7 | 217.71 -> 219.41 -> 219.41 | 0 |
| Rails | WebSocket | 717.35 | 13,918 | 1,865.6 | 5,643.1 | 262.35 -> 272.32 -> 272.80 | 0 |

</details>

Full methodology, server source links, and pure-`up` reproduction steps are in [docs/BENCHMARKS.md](./docs/BENCHMARKS.md) and [benchmarks/README.md](./benchmarks/README.md).

## Quality Gates & Cross-Platform Builds

```bash
# Tests + coverage gate (>= 95% total and src/)
up test --coverage --no-cache tests/

# Static linter (0 issues across src, tests, examples, and benchmark tools)
up lint src/ tests/ examples/ benchmarks/bench_driver.up benchmarks/run_benchmarks.up benchmarks/generate_charts.up benchmarks/servers/uplift/main.up

# Reference documentation generation + coverage gate (>= 95%)
up doc src/ -o docs/api --single docs/REFERENCE.md --check --min-coverage 95

# Cross-compile Windows PE32+ executable
up build -O2 --target x86_64-windows-gnu -o uplift.exe src/main.up
```

## Security and Limitations

> [!WARNING]
> **Experimental network server framework without native TLS termination.** `uplift` is built on the experimental `up` toolchain and does not terminate HTTPS/TLS directly.

Keep the following operational boundaries in mind when deploying `uplift`:

- **TLS and network boundary:** Place `uplift` behind a [TLS](https://en.wikipedia.org/wiki/Transport_Layer_Security)-terminating reverse proxy (such as [nginx](https://github.com/nginx/nginx), [Caddy](https://github.com/caddyserver/caddy), or [Envoy](https://github.com/envoyproxy/envoy)) or a private VPN mesh whenever handling traffic outside localhost.
- **Input validation and hardening:** Configure explicit request body limits, rate limits, CORS origins, and static file root directories appropriate to your deployment. Security depends on your host environment, network policies, and application-level validation.
- **No warranty or liability:** `uplift` is provided as-is without warranty or liability for service outages, security incidents, or data loss.

## License

`uplift` is released under the [Apache License 2.0](LICENSE).
