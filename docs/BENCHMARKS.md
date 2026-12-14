# Benchmarks

> [!NOTE]
> **Benchmarking environment and caveats:** All measurements were collected on a shared local development machine (**AMD Ryzen 9 3900X 12-Core / 24-Thread, 47 GiB RAM, Linux 5.15 WSL2**), not on an isolated bare-metal benchmark runner. Traffic runs over `127.0.0.1` loopback in plaintext HTTP/1.1, SSE, WebSocket, and raw TCP with no TLS termination or database I/O, and the load generator runs on the same host. Background OS activity and virtualization timer ticks introduce variance, especially in `p99` tail latency. Sub-second scenarios record the fastest zero-error run out of 3 consecutive trials for every server. Isolated bare-metal multi-host benchmarks will be published in a future update.

All benchmarks compare `uplift` against 7 production servers on the same machine, with **4 workers per server** and a **100% pure-`up` toolchain**:

- Load generator and RSS profiler: [benchmarks/bench_driver.up](../benchmarks/bench_driver.up) (`upflow` + `asyncio` epoll multiplexing, `/proc` process-tree RSS polling every 15 ms, best-of-3 trials for sub-second scenarios to filter host timer preemption)
- Orchestrator: [benchmarks/run_benchmarks.up](../benchmarks/run_benchmarks.up)
- Chart generator: [benchmarks/generate_charts.up](../benchmarks/generate_charts.up)
- Raw dataset: [benchmarks/results.json](../benchmarks/results.json)
- Public server index and fairness notes: [benchmarks/README.md](../benchmarks/README.md)

## Public Server Source Code (4 Workers Each)

Every competing server implementation is tracked publicly in this repository with matching routes, JSON schemas, 64 KiB static payload, 10-event SSE stream, and WebSocket/TCP echo handler:

| Server | Runtime | Source | Concurrency |
| --- | --- | --- | --- |
| **uplift** | `up` (LLVM 18 `-O3`) | [benchmarks/servers/uplift/main.up](../benchmarks/servers/uplift/main.up) | 4 workers (round-robin acceptor + dual `epoll` I/O lanes per worker) |
| **nginx** | C (nginx) | [benchmarks/servers/nginx/nginx.conf.tmpl](../benchmarks/servers/nginx/nginx.conf.tmpl) | `worker_processes 4`, `epoll`, `sendfile on`, `tcp_nopush on` |
| **actix** | Rust (`actix-web` release) | [benchmarks/servers/actix/src/main.rs](../benchmarks/servers/actix/src/main.rs) | `.workers(4)` |
| **fiber** | Go (`gofiber/fiber` v2) | [benchmarks/servers/fiber/main.go](../benchmarks/servers/fiber/main.go) | `GOMAXPROCS=4` (Go M:N scheduler) |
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

All server scenarios completed with **0 errors**.

## Charts

![Throughput (RPS)](./assets/bench_throughput_dark.svg#gh-dark-mode-only)
![Throughput (RPS)](./assets/bench_throughput_light.svg#gh-light-mode-only)

![Request Latency](./assets/bench_latency_dark.svg#gh-dark-mode-only)
![Request Latency](./assets/bench_latency_light.svg#gh-light-mode-only)

![Execution Time](./assets/bench_time_dark.svg#gh-dark-mode-only)
![Execution Time](./assets/bench_time_light.svg#gh-light-mode-only)

![Peak Memory](./assets/bench_memory_dark.svg#gh-dark-mode-only)
![Peak Memory](./assets/bench_memory_light.svg#gh-light-mode-only)

## Detailed Results

### REST API (10,000 reqs, C=64)

| Server | Wall (ms) | Throughput (req/s) | Avg Lat (us) | p50 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **104.38** | **95,801** | **641.1** | **93.0** | **4.68 -> 4.68 -> 4.68** | **0** |
| fiber | 176.71 | 56,589 | 1,016.6 | 173.4 | 8.81 -> 16.41 -> 16.41 | 0 |
| Minimal API | 252.97 | 39,531 | 1,605.2 | 1,508.0 | 66.16 -> 83.38 -> 86.57 | 0 |
| nginx | 291.69 | 34,283 | 1,765.2 | 397.1 | 14.93 -> 14.93 -> 14.93 | 0 |
| actix | 386.24 | 25,891 | 2,372.5 | 430.9 | 6.04 -> 6.04 -> 6.04 | 0 |
| express | 393.03 | 25,444 | 2,487.9 | 2,161.9 | 345.69 -> 407.32 -> 404.95 | 0 |
| Rails | 6,983.08 | 1,432 | 44,567.3 | 42,417.2 | 263.53 -> 271.06 -> 271.06 | 0 |
| FastAPI | 8,022.07 | 1,247 | 51,200.3 | 50,019.2 | 217.84 -> 218.79 -> 218.79 | 0 |

### File Serving (4,000 x 64 KiB, C=32)

| Server | Wall (ms) | Throughput (req/s) | Avg Lat (us) | p50 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **108.36** | **36,915** | **769.8** | **140.8** | **11.93 -> 11.93 -> 11.93** | **0** |
| nginx | 181.89 | 21,991 | 1,376.7 | 294.8 | 14.88 -> 14.88 -> 14.88 | 0 |
| Minimal API | 272.25 | 14,693 | 2,157.2 | 1,698.7 | 68.96 -> 84.70 -> 88.97 | 0 |
| actix | 396.68 | 10,084 | 3,039.9 | 809.6 | 9.20 -> 9.62 -> 9.62 | 0 |
| express | 615.47 | 6,499 | 4,891.3 | 4,619.9 | 346.44 -> 413.38 -> 407.24 | 0 |
| fiber | 687.28 | 5,820 | 4,561.6 | 157.4 | 10.95 -> 12.95 -> 12.95 | 0 |
| Rails | 1,772.83 | 2,256 | 14,136.2 | 12,983.1 | 265.79 -> 346.03 -> 346.28 | 0 |
| FastAPI | 2,516.03 | 1,590 | 19,987.2 | 11,615.4 | 218.09 -> 234.11 -> 234.11 | 0 |

### SSE Streaming (1,000 streams x 10 events, C=32)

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

### Socket (WebSocket 9,984 x 64B & Raw TCP Echo, C=32)

| Server | Mode | Wall (ms) | Throughput (msg/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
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

## Memory Footprint and Reclamation Notes

- `uplift` holds **4.68 MB to 11.93 MB** flat RSS across every workload with **0 KB growth** after bursts (100% deterministic lexical scope reclamation with no garbage collector).
- On WebSockets, `uplift` delivers **115,281 msg/s** with **183.2 us p99** at **6.44 MB RSS** compared to `fiber` (86,635 msg/s, 2,185.8 us p99, 20.43 MB RSS), `actix` (34,160 msg/s, 12,090.9 us p99, 5.88 MB RSS), and `nginx` TCP stream (24,015 msg/s, 32,887.5 us p99, 14.96 MB RSS).

## Reproducing Benchmarks (Contributors)

See [benchmarks/README.md](../benchmarks/README.md) for full reproduction commands using the pure-`up` benchmark driver and chart generator.
