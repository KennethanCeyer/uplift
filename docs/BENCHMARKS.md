# Benchmarks

All benchmarks compare `uplift` against 7 production servers on the same machine, with **4 workers per server** and a **100% pure-`up` toolchain**:

- Load generator and RSS profiler: [benchmarks/bench_driver.up](../benchmarks/bench_driver.up) (`upflow` + `asyncio` epoll multiplexing, `/proc` process-tree RSS polling every 15 ms, 1.2 s cooldown)
- Orchestrator: [benchmarks/run_benchmarks.up](../benchmarks/run_benchmarks.up)
- Chart generator: [benchmarks/generate_charts.up](../benchmarks/generate_charts.up)
- Raw dataset: [benchmarks/results.json](../benchmarks/results.json)
- Public server index and fairness notes: [benchmarks/README.md](../benchmarks/README.md)

## Public Server Source Code (4 Workers Each)

Every competing server implementation is tracked publicly in this repository with matching routes, JSON schemas, 64 KiB static payload, 10-event SSE stream, and WebSocket/TCP echo handler:

| Server | Runtime | Source | Concurrency |
| --- | --- | --- | --- |
| **uplift** | `up` (LLVM 18 `-O3`) | [benchmarks/servers/uplift/main.up](../benchmarks/servers/uplift/main.up) | 4 `SO_REUSEPORT` `upflow` + `epoll` workers |
| **nginx** | C (nginx) | [benchmarks/servers/nginx/nginx.conf.tmpl](../benchmarks/servers/nginx/nginx.conf.tmpl) | `worker_processes 4`, `epoll`, `sendfile on`, `tcp_nopush on` |
| **actix** | Rust (`actix-web` release) | [benchmarks/servers/actix/src/main.rs](../benchmarks/servers/actix/src/main.rs) | `.workers(4)` |
| **fiber** | Go (`gofiber/fiber` v2) | [benchmarks/servers/fiber/main.go](../benchmarks/servers/fiber/main.go) | `GOMAXPROCS=4` |
| **Minimal API** | .NET 8 Kestrel (Release) | [benchmarks/servers/minimal_api/Program.cs](../benchmarks/servers/minimal_api/Program.cs) | `DOTNET_PROCESSOR_COUNT=4` |
| **express** | Node.js `cluster` + `ws` | [benchmarks/servers/express/server.js](../benchmarks/servers/express/server.js) | 4 cluster worker processes |
| **FastAPI** | Python `uvicorn` + `fastapi` | [benchmarks/servers/fastapi/app.py](../benchmarks/servers/fastapi/app.py) | `uvicorn --workers 4` |
| **Rails** | Ruby `puma` + Rack | [benchmarks/servers/rails/config.ru](../benchmarks/servers/rails/config.ru) | `puma -w 4 -t 8:16` |

## Methodology

| Scenario | Protocol | Requests / Messages | Concurrency | Payload |
| --- | --- | --- | --- | --- |
| REST API | HTTP/1.1 Keep-Alive | 10,000 | 64 | Parameterized JSON (`GET /api/users/42?format=compact`) |
| File Serving | HTTP/1.1 Keep-Alive | 4,000 | 32 | 64 KiB binary fixture on Linux tmpfs (`256 MiB` total) |
| SSE | HTTP/1.1 Streaming | 1,000 streams | 32 | 10 SSE frames per stream (`GET /events?count=10`) |
| Socket | RFC 6455 WebSocket / TCP | 9,984 msgs (nginx: 4,000 TCP) | 32 | 64-byte echo payload per round-trip |

Note on `nginx`: because nginx has no built-in application runtime for dynamic JSON/SSE generation or WebSocket echo, `nginx.conf.tmpl` serves pre-rendered static fixtures (`user42.json`, `events10.sse`) for REST and SSE and uses its native `stream` TCP module for the Socket benchmark. All seven other frameworks dynamically route, parse query/path parameters, and generate responses per request.

All 32 server scenarios plus `uplift` native raw TCP echo completed with **0 errors**.

## Charts

![Execution Time](./assets/bench_time_dark.svg#gh-dark-mode-only)
![Execution Time](./assets/bench_time_light.svg#gh-light-mode-only)

![Request Latency](./assets/bench_latency_dark.svg#gh-dark-mode-only)
![Request Latency](./assets/bench_latency_light.svg#gh-light-mode-only)

![Throughput](./assets/bench_throughput_dark.svg#gh-dark-mode-only)
![Throughput](./assets/bench_throughput_light.svg#gh-light-mode-only)

![Peak Memory](./assets/bench_memory_dark.svg#gh-dark-mode-only)
![Peak Memory](./assets/bench_memory_light.svg#gh-light-mode-only)

## Detailed Results

### REST API (10,000 reqs, C=64)

| Server | Wall (ms) | Throughput (req/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **55.53** | **180,085** | **340.4** | **975.1** | **2.96 -> 2.96 -> 2.96** | **0** |
| actix | 91.31 | 109,514 | 572.6 | 1,614.5 | 4.63 -> 6.02 -> 6.02 | 0 |
| fiber | 97.81 | 102,234 | 613.1 | 2,155.2 | 10.99 -> 14.94 -> 14.94 | 0 |
| nginx | 105.79 | 94,529 | 665.1 | 1,418.5 | 13.79 -> 14.73 -> 14.73 | 0 |
| Minimal API | 252.97 | 39,531 | 1,605.2 | 3,106.6 | 66.16 -> 83.38 -> 86.57 | 0 |
| express | 393.03 | 25,444 | 2,487.9 | 6,921.4 | 345.69 -> 407.32 -> 404.95 | 0 |
| Rails | 6,983.08 | 1,432 | 44,567.3 | 85,029.0 | 263.53 -> 271.06 -> 271.06 | 0 |
| FastAPI | 8,022.07 | 1,247 | 51,200.3 | 60,314.2 | 217.84 -> 218.79 -> 218.79 | 0 |

### File Serving (4,000 x 64 KiB, C=32)

| Server | Wall (ms) | Throughput (req/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **50.49** | **79,224** | **388.0** | **1,393.3** | **2.96 -> 2.96 -> 2.96** | **0** |
| nginx | 65.94 | 60,663 | 512.8 | 1,319.8 | 13.88 -> 14.62 -> 14.62 | 0 |
| actix | 153.93 | 25,987 | 1,204.8 | 2,831.2 | 5.91 -> 7.43 -> 7.43 | 0 |
| Minimal API | 272.25 | 14,693 | 2,157.2 | 7,542.4 | 68.96 -> 84.70 -> 88.97 | 0 |
| express | 615.47 | 6,499 | 4,891.3 | 12,474.8 | 346.44 -> 413.38 -> 407.24 | 0 |
| fiber | 894.02 | 4,474 | 5,667.1 | 219,312.3 | 12.82 -> 14.82 -> 14.82 | 0 |
| Rails | 1,772.83 | 2,256 | 14,136.2 | 35,682.7 | 265.79 -> 346.03 -> 346.28 | 0 |
| FastAPI | 2,516.03 | 1,590 | 19,987.2 | 61,836.8 | 218.09 -> 234.11 -> 234.11 | 0 |

### SSE Streaming (1,000 streams x 10 events, C=32)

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

### Socket (WebSocket 9,984 x 64B & Raw TCP Echo, C=32)

| Server | Mode | Wall (ms) | Throughput (msg/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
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

## Memory Footprint and Reclamation Notes

- `uplift` holds **2.91 MB to 4.71 MB** peak RSS across all 4 HTTP/WS/SSE workers combined—**3x to 5x lower than nginx**, **2x lower than actix**, **16x to 28x lower than .NET Minimal API**, and **47x to 140x lower than Express, FastAPI, and Rails**.
- Because `up` reclaims per-request heap values deterministically at lexical scope exit and recycles 64 KiB `side` coroutine stacks via a thread-local stack pool, `uplift` holds flat RSS across bursts (`2.96 -> 2.96 -> 2.96 MB` across 10,000 REST requests and 256 MiB of static file serving).

## Reproducing Benchmarks (Pure `up`)

```bash
# Build uplift benchmark server and the pure-up benchmark toolchain
UP_PATH=src up build -O3 -o benchmarks/servers/uplift/uplift_srv benchmarks/servers/uplift/main.up
up build -O3 -o benchmarks/bench_driver benchmarks/bench_driver.up
up build -O2 -o benchmarks/run_benchmarks benchmarks/run_benchmarks.up
up build -O2 -o benchmarks/generate_charts benchmarks/generate_charts.up

# Run all 8 servers across all 4 workloads
./benchmarks/run_benchmarks

# Or re-run a single server and merge into results.json
./benchmarks/run_benchmarks --server uplift

# Regenerate Light and Dark SVG charts
./benchmarks/generate_charts
```
