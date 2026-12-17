# Benchmarks

> [!NOTE]
> **Benchmarking environment and methodology:** All measurements were collected on an isolated ephemeral **GCP `n2-standard-8` (Intel Ice Lake Xeon @ 2.60 GHz, 8 vCPU, 31.3 GiB RAM, Ubuntu 24.04.5 LTS, Linux 7.0.0-1021-gcp; [run 50118969076](https://github.com/KennethanCeyer/up/actions/runs/50118969076))** with OS page caches dropped (`echo 3 > /proc/sys/vm/drop_caches`) before timing and automatic VM deletion upon completion. Traffic runs over `127.0.0.1` loopback in plaintext HTTP/1.1, SSE, WebSocket, and raw TCP with no TLS termination or database I/O. Every server runs in Release mode with **4 workers**, **1 warmup run**, and records the **true median of 5 consecutive zero-error trials** (0 errors across all scenarios).

All benchmarks compare `uplift` against 7 production servers on the exact same machine with a **100% pure-`up` toolchain**:

- Load generator and RSS profiler: [benchmarks/bench_driver.up](../benchmarks/bench_driver.up) (`upflow` + `asyncio` epoll multiplexing, `/proc` process-tree RSS polling every 15 ms, 1 warmup + median of 5 trials)
- Orchestrator: [benchmarks/run_benchmarks.up](../benchmarks/run_benchmarks.up)
- Chart generator: [benchmarks/generate_charts.up](../benchmarks/generate_charts.up)
- Raw dataset: [benchmarks/results.json](../benchmarks/results.json)
- Public server index and fairness notes: [benchmarks/README.md](../benchmarks/README.md)

## Public Server Source Code (4 Workers Each)

| Server | Runtime | Source | Concurrency |
| --- | --- | --- | --- |
| **uplift** | `up 0.3.0` (LLVM 18 `-O3`) | [benchmarks/servers/uplift/main.up](../benchmarks/servers/uplift/main.up) | 4 workers (`SO_REUSEPORT` parallel `epoll` workers on Linux; round-robin acceptor on macOS/Windows) |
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

All server scenarios completed with **0 errors**, with `uplift` ranking **#1 in throughput, average latency, and flat RSS across all 4 workloads**.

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
| **uplift** | **27.03** | **370,015** | **152.9** | **117.3** | **6.61 -> 6.61 -> 6.61** | **0** |
| actix | 37.45 | 266,997 | 221.0 | 212.9 | 9.63 -> 9.63 -> 9.63 | 0 |
| fiber | 40.29 | 248,200 | 241.2 | 193.4 | 14.32 -> 15.09 -> 15.25 | 0 |
| nginx (static) | 53.49 | 186,944 | 320.9 | 333.2 | 25.68 -> 25.68 -> 25.68 | 0 |
| Minimal API | 141.28 | 70,780 | 888.8 | 853.8 | 73.78 -> 90.66 -> 92.44 | 0 |
| express | 204.41 | 48,921 | 1,282.0 | 1,194.4 | 420.21 -> 422.13 -> 422.07 | 0 |
| FastAPI | 373.83 | 26,750 | 2,367.2 | 2,266.9 | 233.37 -> 233.40 -> 233.40 | 0 |
| Rails | 1,960.85 | 5,100 | 12,494.2 | 10,362.9 | 440.21 -> 441.94 -> 441.94 | 0 |

### File Serving (4,000 x 64 KiB, C=32)

| Server | Wall (ms) | Throughput (req/s) | Avg Lat (us) | p50 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **27.99** | **142,928** | **209.8** | **178.9** | **7.37 -> 7.37 -> 7.37** | **0** |
| nginx | 30.37 | 131,703 | 228.5 | 211.9 | 25.62 -> 25.62 -> 25.62 | 0 |
| fiber | 31.51 | 126,956 | 237.8 | 158.0 | 11.70 -> 12.13 -> 12.20 | 0 |
| actix | 66.38 | 60,258 | 514.2 | 464.4 | 17.25 -> 17.39 -> 17.39 | 0 |
| Minimal API | 169.80 | 23,557 | 1,342.0 | 1,268.6 | 91.59 -> 105.66 -> 107.72 | 0 |
| express | 228.37 | 17,516 | 1,808.1 | 1,633.9 | 437.86 -> 444.02 -> 443.02 | 0 |
| Rails | 866.11 | 4,618 | 6,899.8 | 6,538.4 | 648.63 -> 656.23 -> 656.23 | 0 |
| FastAPI | 1,134.63 | 3,525 | 9,032.9 | 8,917.6 | 254.03 -> 254.54 -> 254.61 | 0 |

### SSE Streaming (1,000 Streams x 10 Events, C=32)

| Server | Wall (ms) | Throughput (streams/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **12.41** | **80,582** | **333.0** | **1,148.8** | **6.58 -> 6.58 -> 6.58** | **0** |
| nginx (static) | 14.14 | 70,741 | 383.0 | 1,564.1 | 25.91 -> 25.91 -> 25.91 | 0 |
| actix | 16.06 | 62,283 | 441.3 | 1,038.2 | 8.73 -> 8.78 -> 8.82 | 0 |
| fiber | 21.67 | 46,141 | 621.8 | 2,962.8 | 10.72 -> 10.98 -> 11.81 | 0 |
| Minimal API | 48.61 | 20,572 | 1,472.1 | 2,196.1 | 82.61 -> 92.20 -> 94.15 | 0 |
| express | 69.96 | 14,294 | 2,134.8 | 4,947.5 | 422.31 -> 424.16 -> 424.33 | 0 |
| FastAPI | 151.63 | 6,595 | 4,720.4 | 5,646.4 | 237.20 -> 237.27 -> 237.27 | 0 |
| Rails | 239.20 | 4,181 | 7,478.7 | 10,395.3 | 389.35 -> 389.82 -> 389.82 | 0 |

### Socket (WebSocket 9,984 x 64B & Raw TCP Echo, C=32)

| Server | Mode | Wall (ms) | Throughput (msg/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift (TCP)** | Raw TCP | **26.34** | **379,043** | **67.2** | **1,055.2** | **6.90 -> 6.90 -> 6.90** | **0** |
| **uplift (WS)** | WebSocket | **28.50** | **350,314** | **63.0** | **842.9** | **6.60 -> 6.60 -> 6.60** | **0** |
| actix | WebSocket | 29.57 | 337,669 | 83.5 | 209.2 | 9.18 -> 9.36 -> 9.36 | 0 |
| fiber | WebSocket | 31.24 | 319,633 | 85.6 | 395.3 | 15.45 -> 15.99 -> 16.33 | 0 |
| express | WebSocket | 75.02 | 133,080 | 192.4 | 1,954.4 | 369.83 -> 371.01 -> 371.06 | 0 |
| nginx | TCP stream | 40.22 | 99,455 | 280.2 | 1,150.7 | 25.04 -> 25.04 -> 25.04 | 0 |
| Minimal API | WebSocket | 101.16 | 98,699 | 292.0 | 943.4 | 84.63 -> 89.99 -> 90.57 | 0 |
| FastAPI | WebSocket | 109.06 | 91,546 | 296.1 | 569.3 | 235.04 -> 235.15 -> 235.15 | 0 |
| Rails | WebSocket | 175.16 | 56,998 | 479.0 | 1,482.4 | 445.87 -> 447.38 -> 447.38 | 0 |

## Reproducing on GCP `n2-standard-8`

```bash
gh workflow run bench-n2-gcp.yml -R KennethanCeyer/up --ref main \
  -f ref=main -f suite=repo -f target_repo=uplift -f bench_profile=web-servers
```
