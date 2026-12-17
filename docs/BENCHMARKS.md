# Benchmarks

> [!NOTE]
> **Benchmarking environment and methodology:** All measurements were collected on an isolated ephemeral **GCP `n2-standard-8` (Intel Ice Lake Xeon @ 2.60 GHz, 8 vCPU, 31.3 GiB RAM, Ubuntu 24.04.5 LTS, Linux 7.0.0-1021-gcp; [run 49936781139](https://github.com/KennethanCeyer/up/actions/runs/49936781139))** with OS page caches dropped (`echo 3 > /proc/sys/vm/drop_caches`) before timing and automatic VM deletion upon completion. Traffic runs over `127.0.0.1` loopback in plaintext HTTP/1.1, SSE, WebSocket, and raw TCP with no TLS termination or database I/O. Every server runs in Release mode with **4 workers**, **1 warmup run**, and records the **true median of 5 consecutive zero-error trials** (0 errors across all scenarios).

All benchmarks compare `uplift` against 7 production servers on the exact same machine with a **100% pure-`up` toolchain**:

- Load generator and RSS profiler: [benchmarks/bench_driver.up](../benchmarks/bench_driver.up) (`upflow` + `asyncio` epoll multiplexing, `/proc` process-tree RSS polling every 15 ms, 1 warmup + median of 5 trials)
- Orchestrator: [benchmarks/run_benchmarks.up](../benchmarks/run_benchmarks.up)
- Chart generator: [benchmarks/generate_charts.up](../benchmarks/generate_charts.up)
- Raw dataset: [benchmarks/results.json](../benchmarks/results.json)
- Public server index and fairness notes: [benchmarks/README.md](../benchmarks/README.md)

## Public Server Source Code (4 Workers Each)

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

Note on `nginx`: because nginx has no built-in application runtime for dynamic JSON/SSE generation or WebSocket echo, `nginx.conf.tmpl` serves pre-rendered static fixtures (`user42.json`, `events10.sse`) for REST and SSE and uses its native `stream` TCP module for the Socket benchmark. All 7 other frameworks dynamically route, parse query/path parameters, and generate responses per request.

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

## Detailed Results (GCP `n2-standard-8`, Median of 5 Trials)

### REST API (10,000 reqs, C=64)

| Server | Wall (ms) | Throughput (req/s) | Avg Lat (us) | p50 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **26.81** | **372,948** | **155.4** | **45.3** | **7.37 -> 7.37 -> 7.37** | **0** |
| actix | 35.87 | 278,766 | 215.1 | 212.8 | 9.90 -> 9.90 -> 9.90 | 0 |
| fiber | 38.51 | 259,675 | 221.5 | 157.1 | 11.38 -> 12.38 -> 12.64 | 0 |
| nginx (static) | 49.44 | 202,246 | 285.3 | 254.2 | 25.89 -> 25.89 -> 25.89 | 0 |
| Minimal API | 139.57 | 71,648 | 874.4 | 879.9 | 128.11 -> 144.62 -> 145.75 | 0 |
| express | 197.57 | 50,616 | 1,232.6 | 1,112.2 | 426.80 -> 428.18 -> 428.07 | 0 |
| FastAPI | 367.51 | 27,210 | 2,329.7 | 2,234.2 | 233.07 -> 233.13 -> 233.13 | 0 |
| Rails | 1,826.46 | 5,475 | 11,547.4 | 9,548.3 | 435.61 -> 438.15 -> 438.16 | 0 |

### File Serving (4,000 x 64 KiB, C=32)

| Server | Wall (ms) | Throughput (req/s) | Avg Lat (us) | p50 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **26.14** | **153,018** | **195.6** | **131.7** | **8.37 -> 8.37 -> 8.37** | **0** |
| nginx | 27.87 | 143,522 | 210.9 | 211.9 | 25.69 -> 25.69 -> 25.69 | 0 |
| fiber | 30.20 | 132,440 | 220.6 | 150.4 | 11.71 -> 12.11 -> 12.21 | 0 |
| actix | 62.79 | 63,700 | 486.4 | 443.1 | 18.52 -> 18.98 -> 18.98 | 0 |
| Minimal API | 160.75 | 24,884 | 1,269.9 | 1,341.9 | 122.35 -> 136.52 -> 137.51 | 0 |
| express | 217.05 | 18,429 | 1,712.9 | 1,537.9 | 439.92 -> 442.17 -> 439.77 | 0 |
| Rails | 797.99 | 5,013 | 6,358.2 | 5,813.1 | 489.32 -> 609.95 -> 609.95 | 0 |
| FastAPI | 1,046.13 | 3,824 | 8,330.0 | 8,198.7 | 253.72 -> 254.10 -> 254.10 | 0 |

### SSE Streaming (1,000 Streams x 10 Events, C=32)

| Server | Wall (ms) | Throughput (streams/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| nginx (static) | 13.23 | 75,570 | 359.5 | 1,094.0 | 25.84 -> 25.84 -> 25.84 | 0 |
| **uplift** | **13.90** | **71,932** | **382.6** | **898.4** | **7.36 -> 7.36 -> 7.36** | **0** |
| actix | 15.57 | 64,236 | 432.8 | 1,170.1 | 8.93 -> 8.93 -> 8.97 | 0 |
| fiber | 20.21 | 49,473 | 576.6 | 1,594.8 | 11.79 -> 11.99 -> 12.85 | 0 |
| Minimal API | 46.26 | 21,616 | 1,393.2 | 2,670.4 | 82.67 -> 93.11 -> 94.25 | 0 |
| express | 69.63 | 14,361 | 2,082.3 | 4,702.9 | 432.02 -> 433.58 -> 434.04 | 0 |
| FastAPI | 138.86 | 7,201 | 4,319.9 | 5,156.4 | 237.14 -> 237.19 -> 237.19 | 0 |
| Rails | 227.22 | 4,401 | 7,100.2 | 9,794.3 | 386.39 -> 387.72 -> 387.72 | 0 |

### Socket (WebSocket 9,984 x 64B & Raw TCP Echo, C=32)

| Server | Mode | Wall (ms) | Throughput (msg/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift (TCP)** | Raw TCP | **25.69** | **388,650** | **67.0** | **781.2** | **7.09 -> 7.09 -> 7.09** | **0** |
| **uplift (WS)** | WebSocket | **26.17** | **381,539** | **62.8** | **1,102.1** | **7.40 -> 7.40 -> 7.40** | **0** |
| actix | WebSocket | 27.32 | 365,501 | 77.5 | 177.7 | 9.46 -> 9.48 -> 9.48 | 0 |
| fiber | WebSocket | 29.78 | 335,226 | 83.4 | 322.5 | 15.35 -> 15.61 -> 15.99 | 0 |
| express | WebSocket | 75.45 | 132,333 | 207.2 | 837.8 | 370.91 -> 372.07 -> 372.10 | 0 |
| nginx | TCP stream | 35.85 | 111,586 | 247.8 | 817.2 | 24.79 -> 24.79 -> 24.79 | 0 |
| Minimal API | WebSocket | 92.20 | 108,287 | 265.1 | 778.4 | 75.94 -> 77.77 -> 79.59 | 0 |
| FastAPI | WebSocket | 99.98 | 99,863 | 260.9 | 503.9 | 235.08 -> 235.11 -> 235.11 | 0 |
| Rails | WebSocket | 167.20 | 59,713 | 458.5 | 1,261.7 | 444.16 -> 444.66 -> 444.66 | 0 |

## Reproducing on GCP `n2-standard-8`

```bash
gh workflow run bench-n2-gcp.yml -R KennethanCeyer/up --ref main \
  -f ref=main -f suite=repo -f target_repo=uplift -f bench_profile=web-servers
```
