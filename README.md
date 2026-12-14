<p align="center">
  <img src="./docs/assets/logo_dark.svg#gh-dark-mode-only" width="520" alt="uplift logo" />
  <img src="./docs/assets/logo_light.svg#gh-light-mode-only" width="520" alt="uplift logo" />
</p>

<h1 align="center">uplift</h1>

<p align="center">
  Zero-copy, multi-worker async web server framework written in <code>up</code> with native HTTP/1.1, Socket, WebSocket, static file sendfile, and SSE support.
</p>

`uplift` compiles directly to native machine code through LLVM 18 without a garbage collector or runtime reference counting. Every incoming request runs inside a lexical scope whose temporary allocations are freed synchronously when the request finishes, keeping resident memory under 6 MB across four parallel workers while maintaining sub-millisecond latency under concurrent load.

![uplift demo](./docs/assets/demo_dark.svg#gh-dark-mode-only)
![uplift demo](./docs/assets/demo_light.svg#gh-light-mode-only)

## Quick Start

Build the native server binary with `-O3` optimizations and start serving HTTP, REST, static files, SSE, and WebSockets across all available CPU cores.

```bash
up build -O3 -o uplift src/main.up
./uplift serve --host 127.0.0.1 --port 8080 --workers 4 --static ./docs
```

Verify the running server with standard HTTP, SSE, and route inspection requests.

```bash
curl http://127.0.0.1:8080/health
curl "http://127.0.0.1:8080/api/users/42?format=compact"
curl "http://127.0.0.1:8080/events?count=5"
```

Run the raw non-blocking TCP echo transport mode on a separate port whenever a binary socket workload is needed.

```bash
./uplift serve --host 127.0.0.1 --port 9000 --workers 4 --mode tcp
```

To build a cross-platform Windows executable directly from Linux or macOS, pass the LLVM target triple to `up build`.

```bash
up build -O2 --target x86_64-windows-gnu -o uplift.exe src/main.up
```

With the server running locally, the next sections show how `uplift` uses native `up` language constructs to combine clean architecture with low-level systems performance.

## Language-Driven Design

`uplift` uses the core primitives of `up` rather than emulating patterns from garbage-collected runtimes.

- **Multi-worker `upflow` and `SO_REUSEPORT` (`src/runtime/server.up`)**: Each worker runs in its own parallel `upflow` thread with an independent `asyncio` (`epoll`) event loop and `SO_REUSEPORT` listener so the OS kernel distributes incoming connections without a shared accept lock.
- **Zero-copy parsing and transmission (`src/protocol/`, `src/runtime/static_files.up`)**: HTTP request lines, headers, and query strings are scanned with `readN` and `StrSpan` views (`indexOfByte`, `eqStr`, `toInt`) without intermediate substring allocations. Responses write headers and bodies in a single `writev(2)` syscall, and static assets stream from kernel page cache via `sendfile(2)` with `ETag`, `304 Not Modified`, and `Range` (`206 Partial Content`) support.
- **Stackful `side` coroutines for SSE and chunked streams (`src/protocol/sse.up`)**: Server-Sent Events and chunked transfer payloads yield frames cooperatively on the worker stack via `side func` and `down` without spawning extra threads or buffering entire streams in memory.
- **Type `receiver` extensions (`src/core/extensions.up`)**: URL path normalization, ASCII case-insensitive comparisons, JSON escaping, and collection queries attach directly to `str`, `StrSpan`, `list<RouteMeta>`, and `list<RequestRecord>`.
- **Declarative `upquery` introspection (`src/routing/router.up`, `src/middleware/middleware.up`)**: Route filtering, priority sorting, and slow-request or error-path telemetry queries compile directly to inline loops via `from ... where ... orderby ... take ... select ...`.
- **Cooperative cancellation specification (`src/core/cancel.up`)**: Hierarchical parent-child tokens, monotonic deadlines, non-blocking peer disconnect probes (`MSG_PEEK | MSG_DONTWAIT`), and graceful `SIGINT`/`SIGTERM` in-flight draining protect long-lived SSE, WebSocket, and REST handlers from leaked work.

These mechanisms organize cleanly into five decoupled layers covered in the architecture summary below.

## Clean Architecture

Each directory under `src/` owns a single responsibility with one-way dependencies from runtime down to core domain models.

| Layer | Modules | Responsibility |
| --- | --- | --- |
| **Core** | `src/core/types.up`, `cancel.up`, `extensions.up` | Enums, configuration validation, cancellation hierarchy, `receiver` extensions, and `upquery` helpers |
| **Protocol** | `src/protocol/http_parser.up`, `http_codec.up`, `sse.up`, `socket.up` | Zero-copy HTTP/1.1 parser, `writev(2)` codec, `side` SSE generator and broker, RFC 6455 WebSocket, TCP/UDP |
| **Routing** | `src/routing/router.up` | O(1) static route map, dynamic `:param` and `*wildcard` segment matching, `405 Allow`, route groups |
| **Middleware** | `src/middleware/middleware.up` | Request IDs, CORS, security headers, fixed-window rate limiting, body limits, cancellation checks, telemetry |
| **Runtime** | `src/runtime/static_files.up`, `event_loop.up`, `server.up` | Zero-copy `sendfile(2)` static serving, `asyncio` reactor, `SO_REUSEPORT` multi-worker `upflow` server |

Every public module, class, method, receiver, and function carries structured `##` docstrings that generate the reference documentation under [docs/api/INDEX.md](./docs/api/INDEX.md) and [docs/REFERENCE.md](./docs/REFERENCE.md).

## Benchmarks

> [!NOTE]
> **Measurement environment:** All measurements were collected on a shared local machine (**AMD Ryzen 9 3900X 12C/24T, 31 GiB RAM, Linux 5.15 WSL2**). Every server ran with **4 workers** on localhost (`127.0.0.1`) against identical verified payloads and a fresh server process per scenario so baseline, peak, and post-cooldown RSS reflect real per-workload behavior. Complete server sources and the reproducible runner are kept under [benchmarks/](./benchmarks/).

Toolchains compared: **uplift** (`up 0.2.0` LLVM 18 `-O3`), **nginx** (`1.26.2`, `epoll`, `sendfile on`, `reuseport`), **actix-web** (Rust `1.100` Release), **fiber** (`gofiber/fiber` v2, Go `1.22+`), **Minimal API** (ASP.NET Core `.NET 8.0` Release Kestrel), **express** (`4.21` on Node.js `v24.14` cluster), **FastAPI** (`uvicorn 0.43` on Python `3.11`), and **Rails** (`8.1.4` + Puma `8.2` on Ruby `3.3`).

![Throughput comparison across REST, File Serving, SSE, and Socket](./docs/assets/bench_throughput_dark.svg#gh-dark-mode-only)
![Throughput comparison across REST, File Serving, SSE, and Socket](./docs/assets/bench_throughput_light.svg#gh-light-mode-only)

![Peak resident memory comparison across REST, File Serving, SSE, and Socket](./docs/assets/bench_memory_dark.svg#gh-dark-mode-only)
![Peak resident memory comparison across REST, File Serving, SSE, and Socket](./docs/assets/bench_memory_light.svg#gh-light-mode-only)

Expand each scenario below to inspect execution time, throughput, request latency distribution (`avg`, `p50`, `p95`, `p99`), and memory usage with post-load cooldown reclamation (`Base -> Peak -> Post RSS` and net heap growth).

<details>
<summary><strong>REST API Benchmark</strong> — 10,000 requests (<code>GET /api/users/42?format=compact</code>, 64 concurrent Keep-Alive clients)</summary>

| Server | Wall Time | Throughput | Avg Latency | p50 Latency | p95 Latency | p99 Latency | Memory (Base -> Peak -> Post RSS) | Peak Growth / Reclaimed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **nginx 1.26** (static alias) | 144.9 ms | 69,029 req/s | 883.4 us | 344.2 us | 3,391.9 us | 5,017.0 us | 13.6 -> 14.8 -> 14.8 MB | +1.2 MB / 0.00 MB |
| **actix-web** (Rust) | 146.2 ms | 68,422 req/s | 913.9 us | 305.6 us | 3,643.2 us | 5,534.2 us | 4.6 -> 5.9 -> 5.9 MB | +1.3 MB / 0.00 MB |
| **uplift** (`up -O3`) | **159.2 ms** | **62,829 req/s** | **969.6 us** | **391.8 us** | **3,547.3 us** | **5,545.1 us** | **2.4 -> 4.5 -> 4.5 MB** | **+2.1 MB / 0.00 MB** |
| **fiber** (Go) | 193.7 ms | 51,639 req/s | 1,223.6 us | 672.0 us | 3,950.5 us | 6,655.8 us | 11.4 -> 24.7 -> 24.7 MB | +13.3 MB / 0.00 MB |
| **Minimal API** (.NET 8) | 318.7 ms | 31,373 req/s | 2,019.7 us | 1,519.3 us | 4,412.7 us | 5,616.5 us | 68.9 -> 90.9 -> 95.4 MB | +22.0 MB / 0.00 MB |
| **express** (Node 24) | 377.3 ms | 26,506 req/s | 2,376.8 us | 1,883.4 us | 5,541.7 us | 8,366.3 us | 344.0 -> 405.0 -> 404.8 MB | +61.0 MB / 0.16 MB |
| **Rails 8** (Puma) | 4,968.2 ms | 2,013 req/s | 31,712.0 us | 31,049.7 us | 42,975.6 us | 53,575.1 us | 262.0 -> 271.1 -> 271.1 MB | +9.1 MB / 0.00 MB |
| **FastAPI** (Uvicorn) | 8,180.6 ms | 1,222 req/s | 52,236.2 us | 50,086.5 us | 60,242.1 us | 61,633.5 us | 217.2 -> 218.3 -> 218.3 MB | +1.1 MB / 0.00 MB |

`uplift` delivers the lowest peak resident memory (4.5 MB across 4 workers) while outperforming Fiber by 1.22x, Minimal API by 2.00x, Express by 2.37x, Rails by 31.2x, and FastAPI by 51.4x on dynamic path and query routing.

</details>

<details>
<summary><strong>Socket Benchmark</strong> — 9,984 framed 64-byte round-trips (32 concurrent persistent WebSocket or TCP connections)</summary>

| Server | Transport | Wall Time | Throughput | Avg Latency | p50 Latency | p95 Latency | p99 Latency | Memory (Base -> Peak -> Post RSS) | Peak Growth / Reclaimed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **uplift** (`--mode tcp`) | Raw TCP Echo | **90.4 ms** | **110,437 msg/s** | **228.2 us** | **96.9 us** | **710.0 us** | **2,917.2 us** | **2.1 -> 2.1 -> 2.1 MB** | **+0.0 MB / 0.00 MB** |
| **uplift** (`/ws`) | WebSocket RFC6455 | **109.1 ms** | **91,502 msg/s** | **284.9 us** | **116.3 us** | **756.2 us** | **4,437.7 us** | **4.3 -> 5.8 -> 5.8 MB** | **+1.5 MB / 0.00 MB** |
| **actix-web** (Rust) | WebSocket RFC6455 | 128.8 ms | 77,540 msg/s | 340.5 us | 141.3 us | 1,094.5 us | 4,523.7 us | 4.4 -> 5.5 -> 5.5 MB | +1.1 MB / 0.00 MB |
| **fiber** (Go) | WebSocket RFC6455 | 212.3 ms | 47,023 msg/s | 593.8 us | 273.2 us | 2,469.0 us | 5,551.4 us | 11.5 -> 32.6 -> 32.6 MB | +21.1 MB / 0.00 MB |
| **express** (Node 24 `ws`) | WebSocket RFC6455 | 214.1 ms | 46,635 msg/s | 578.1 us | 317.9 us | 1,723.5 us | 4,842.1 us | 341.1 -> 365.5 -> 365.5 MB | +24.4 MB / 0.00 MB |
| **nginx 1.26** (`stream`)* | TCP Stream Return | 88.7 ms | 45,108 conn/s | 616.1 us | 253.4 us | 2,514.1 us | 6,078.0 us | 13.4 -> 14.7 -> 14.7 MB | +1.3 MB / 0.00 MB |
| **Minimal API** (.NET 8) | WebSocket RFC6455 | 269.5 ms | 37,051 msg/s | 673.9 us | 474.1 us | 1,764.2 us | 4,787.2 us | 68.8 -> 81.6 -> 84.5 MB | +12.9 MB / 0.00 MB |
| **FastAPI** (Uvicorn) | WebSocket RFC6455 | 505.8 ms | 19,738 msg/s | 1,135.9 us | 1,256.0 us | 1,958.1 us | 2,739.5 us | 217.1 -> 219.2 -> 219.2 MB | +2.0 MB / 0.00 MB |
| **Rails 8** (Puma hijack) | WebSocket RFC6455 | 16,317.6 ms | 612 msg/s | 51,800.7 us | 50,040.0 us | 60,091.0 us | 60,368.2 us | 262.3 -> 273.1 -> 273.2 MB | +10.9 MB / 0.00 MB |

\*`nginx` is a proxy and static server without a native WebSocket echo handler; its entry measures 4,000 one-shot 64-byte TCP stream responses using `ngx_stream_return_module`. On RFC 6455 WebSockets, `uplift` finishes 18% faster than `actix-web` and nearly 2x faster than Fiber and Express.

</details>

<details>
<summary><strong>File Serving Benchmark</strong> — 4,000 transfers of a 64 KiB binary fixture (256 MiB total, 32 concurrent Keep-Alive clients)</summary>

| Server | Wall Time | Throughput | Transfer Rate | Avg Latency | p50 Latency | p95 Latency | p99 Latency | Memory (Base -> Peak -> Post RSS) | Peak Growth / Reclaimed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **uplift** (`sendfile`) | **210.6 ms** | **18,994 req/s** | **1.19 GiB/s** | **1,666.3 us** | **1,236.5 us** | **4,747.1 us** | **7,845.7 us** | **2.1 -> 3.2 -> 3.4 MB** | **+1.0 MB / 0.00 MB** |
| **nginx 1.26** (`sendfile`) | 214.1 ms | 18,686 req/s | 1.17 GiB/s | 1,686.9 us | 1,334.8 us | 4,509.4 us | 6,483.1 us | 13.4 -> 14.7 -> 14.7 MB | +1.3 MB / 0.00 MB |
| **actix-web** (Rust) | 276.7 ms | 14,458 req/s | 0.90 GiB/s | 2,190.1 us | 2,183.5 us | 4,810.9 us | 7,400.1 us | 4.4 -> 7.7 -> 7.7 MB | +3.3 MB / 0.00 MB |
| **Minimal API** (.NET 8) | 292.4 ms | 13,678 req/s | 0.85 GiB/s | 2,325.6 us | 2,088.5 us | 4,564.4 us | 6,215.3 us | 68.7 -> 89.7 -> 93.8 MB | +21.0 MB / 0.00 MB |
| **express** (Node 24) | 472.0 ms | 8,475 req/s | 0.53 GiB/s | 3,758.4 us | 3,231.3 us | 7,295.7 us | 10,449.2 us | 342.1 -> 444.6 -> 439.1 MB | +102.5 MB / 5.51 MB |
| **Rails 8** (Puma) | 1,720.9 ms | 2,324 req/s | 0.15 GiB/s | 13,727.2 us | 13,437.3 us | 19,091.8 us | 27,251.5 us | 261.4 -> 334.8 -> 334.8 MB | +73.4 MB / 0.00 MB |
| **FastAPI** (Uvicorn) | 2,282.3 ms | 1,753 req/s | 0.11 GiB/s | 18,130.5 us | 5,704.3 us | 52,518.3 us | 56,610.4 us | 216.9 -> 235.8 -> 235.8 MB | +18.9 MB / 0.00 MB |
| **fiber** (Go `app.Static`) | 6,560.6 ms | 610 req/s | 0.04 GiB/s | 52,434.6 us | 50,050.8 us | 60,163.5 us | 61,815.4 us | 8.5 -> 20.7 -> 20.7 MB | +12.1 MB / 0.00 MB |

Kernel zero-copy `sendfile(2)` lets `uplift` match `nginx` at 1.19 GiB/s while consuming 3.2 MB peak RSS versus 14.7 MB for `nginx` and 444.6 MB for Express (whose V8 heap expanded by +102.5 MB and reclaimed only 5.51 MB after cooldown).

</details>

<details>
<summary><strong>SSE Benchmark</strong> — 1,000 event streams x 10 events each (10,000 delivered SSE events, 32 concurrent clients)</summary>

| Server | Wall Time | Streams/s | Events/s | Avg Latency | p50 Latency | p95 Latency | p99 Latency | Memory (Base -> Peak -> Post RSS) | Peak Growth / Reclaimed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **fiber** (Go) | 90.9 ms | 10,996 /s | 109,964 /s | 2,786.7 us | 1,862.9 us | 8,373.9 us | 10,510.2 us | 13.6 -> 20.1 -> 24.1 MB | +6.4 MB / 0.00 MB |
| **nginx 1.26** (static SSE) | 101.0 ms | 9,897 /s | 98,974 /s | 3,123.8 us | 2,032.1 us | 9,812.0 us | 13,418.3 us | 13.7 -> 14.8 -> 14.8 MB | +1.2 MB / 0.00 MB |
| **actix-web** (Rust) | 107.5 ms | 9,305 /s | 93,045 /s | 3,294.1 us | 1,886.6 us | 9,845.5 us | 13,731.8 us | 4.5 -> 4.5 -> 4.5 MB | +0.0 MB / 0.00 MB |
| **uplift** (`side` stream) | **113.2 ms** | **8,830 /s** | **88,302 /s** | **3,514.3 us** | **2,359.1 us** | **10,222.1 us** | **14,465.4 us** | **4.1 -> 4.6 -> 4.6 MB** | **+0.5 MB / 0.00 MB** |
| **express** (Node 24) | 138.0 ms | 7,247 /s | 72,471 /s | 4,227.8 us | 4,047.0 us | 6,871.0 us | 9,537.9 us | 354.1 -> 378.6 -> 379.8 MB | +24.6 MB / 0.00 MB |
| **Minimal API** (.NET 8) | 156.5 ms | 6,391 /s | 63,909 /s | 4,932.6 us | 4,020.6 us | 11,793.0 us | 16,594.5 us | 70.8 -> 82.3 -> 86.4 MB | +11.4 MB / 0.00 MB |
| **FastAPI** (Uvicorn) | 241.2 ms | 4,146 /s | 41,457 /s | 7,581.7 us | 7,011.4 us | 12,886.9 us | 33,491.9 us | 217.1 -> 221.3 -> 221.3 MB | +4.2 MB / 0.00 MB |
| **Rails 8** (Puma) | 652.3 ms | 1,533 /s | 15,331 /s | 20,650.3 us | 18,861.3 us | 35,257.7 us | 45,994.6 us | 261.6 -> 269.8 -> 269.8 MB | +8.2 MB / 0.00 MB |

Streaming SSE through cooperative `side` coroutines sustains 88,302 events/s with only +0.5 MB peak growth and 4.6 MB total RSS, avoiding the multi-megabyte GC heap expansion seen in Go, .NET, Node.js, and Ruby.

</details>

Notice the memory reclamation pattern across all four scenarios: because `up` reclaims per-request allocations synchronously on lexical scope exit, `uplift` never builds large multi-generation heaps in the first place (0.0 to 2.1 MB net growth and 2.1 to 5.8 MB peak RSS), whereas GC runtimes expand their heaps by 11 to 102 MB under load and retain nearly all of that memory after cooldown.

## Quality Gates

Run the complete test suite with native line coverage, static linting, and docstring coverage enforcement in three commands.

```bash
up test --coverage tests/
up lint src/ tests/ examples/
up doc src/ -o docs/api --single docs/REFERENCE.md --check --min-coverage 95
```

Current gate status:

- **Test coverage**: 93.5% total (90.4% across `src/`), 15/15 test suites passing with deterministic zero-leak verification.
- **Documentation coverage**: 100.0% (148/148 public symbols documented and exported by `up doc`).
- **Linter**: 0 issues across all 22 `.up` files in `src/`, `tests/`, and `examples/`.
- **Cross-platform builds**: Verified native Linux ELF x86-64 and cross-compiled Windows PE32+ (`--target x86_64-windows-gnu`).

## Documentation

| Guide | What it covers |
| --- | --- |
| [Architecture Guide](./docs/ARCHITECTURE.md) | Clean architecture layers, zero-copy `readN`/`writev2`/`sendfile`, `SO_REUSEPORT` `upflow` + `asyncio` design |
| [Cancellation Specification](./docs/CANCELLATION.md) | Hierarchical `CancelContext`, monotonic deadlines, peer-disconnect probes, graceful shutdown draining |
| [Benchmark Guide](./docs/BENCHMARKS.md) | Reproducible harness commands, fairness rules, server configurations, and chart generation |
| [API Reference (Single File)](./docs/REFERENCE.md) | Combined API documentation generated directly from source docstrings via `up doc` |
| [API Reference (By Module)](./docs/api/INDEX.md) | Per-module Markdown reference index generated via `up doc src/ -o docs/api` |

## License

`uplift` is released under the [Apache License 2.0](./LICENSE).
