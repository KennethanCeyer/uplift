# Benchmarks

All benchmarks compare `uplift` against 7 production servers on the same machine, with **4 workers per server** and a **100% pure-`up` toolchain**:

- Load generator & RSS profiler: [benchmarks/bench_driver.up](../benchmarks/bench_driver.up) (`upflow` + `asyncio` epoll multiplexing, `/proc` process-tree RSS polling every 15 ms, 1.2 s cooldown)
- Orchestrator: [benchmarks/run_benchmarks.up](../benchmarks/run_benchmarks.up)
- Chart generator: [benchmarks/generate_charts.up](../benchmarks/generate_charts.up)
- Raw dataset: [benchmarks/results.json](../benchmarks/results.json)

## Methodology

| Scenario | Protocol | Requests / Messages | Concurrency | Payload |
| --- | --- | --- | --- | --- |
| REST API | HTTP/1.1 Keep-Alive | 10,000 | 64 | Parameterized JSON (`GET /api/users/42?format=compact`) |
| File Serving | HTTP/1.1 Keep-Alive | 4,000 | 32 | 64 KiB binary fixture on Linux tmpfs (`256 MiB` total) |
| SSE | HTTP/1.1 Streaming | 1,000 streams | 32 | 10 SSE frames per stream (`GET /events?count=10`) |
| Socket | RFC 6455 WebSocket / TCP | 9,984 msgs (nginx: 4,000 TCP) | 32 | 64-byte echo payload per round-trip |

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
| **uplift** | **88.85** | **112,543** | **552.9** | **1,540.4** | **2.38 -> 4.27 -> 4.27** | **0** |
| nginx | 95.53 | 104,676 | 601.5 | 929.6 | 14.01 -> 14.80 -> 14.80 | 0 |
| actix | 78.39 | 127,570 | 484.8 | 968.2 | 4.60 -> 6.01 -> 6.01 | 0 |
| fiber | 74.93 | 133,461 | 466.3 | 4,427.4 | 9.48 -> 19.15 -> 19.35 | 0 |
| Minimal API | 240.75 | 41,537 | 1,511.9 | 6,994.6 | 69.06 -> 89.51 -> 93.30 | 0 |
| express | 416.67 | 24,000 | 2,648.5 | 7,249.9 | 339.34 -> 408.48 -> 406.85 | 0 |
| Rails | 5,832.70 | 1,714 | 37,234.0 | 64,358.7 | 262.68 -> 271.46 -> 271.46 | 0 |
| FastAPI | 8,214.28 | 1,217 | 52,237.4 | 60,331.0 | 217.94 -> 218.77 -> 218.77 | 0 |

### File Serving (4,000 x 64 KiB, C=32)

| Server | Wall (ms) | Throughput (req/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **340.68** | **11,741** | **2,660.9** | **5,815.9** | **4.54 -> 5.01 -> 5.01** | **0** |
| nginx | 369.69 | 10,820 | 2,655.7 | 5,829.0 | 13.09 -> 14.54 -> 14.54 | 0 |
| actix | 158.93 | 25,168 | 1,250.3 | 3,276.6 | 5.94 -> 6.74 -> 6.74 | 0 |
| Minimal API | 436.29 | 9,168 | 3,381.1 | 7,930.8 | 69.77 -> 87.15 -> 90.01 | 0 |
| express | 800.42 | 4,997 | 6,304.7 | 14,928.0 | 342.56 -> 387.62 -> 385.15 | 0 |
| Rails | 1,637.23 | 2,443 | 13,002.2 | 31,502.5 | 265.91 -> 353.26 -> 353.48 | 0 |
| FastAPI | 2,465.43 | 1,622 | 19,594.3 | 56,496.2 | 218.79 -> 239.31 -> 239.31 | 0 |
| fiber | 6,626.78 | 604 | 52,789.0 | 60,235.5 | 11.06 -> 21.56 -> 21.56 | 0 |

### SSE Streaming (1,000 streams x 10 events, C=32)

| Server | Wall (ms) | Streams/s | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **54.13** | **18,475** | **1,615.9** | **5,165.8** | **2.70 -> 3.22 -> 3.22** | **0** |
| nginx | 11.56 | 86,523 | 317.5 | 864.7 | 13.46 -> 14.66 -> 14.66 | 0 |
| actix | 15.74 | 63,530 | 430.6 | 1,512.5 | 7.84 -> 7.84 -> 7.84 | 0 |
| fiber | 22.69 | 44,077 | 658.8 | 4,549.8 | 10.61 -> 21.39 -> 21.39 | 0 |
| Minimal API | 78.94 | 12,667 | 2,449.0 | 10,970.4 | 68.83 -> 82.62 -> 86.81 | 0 |
| express | 177.01 | 5,649 | 5,521.3 | 14,249.2 | 337.20 -> 359.81 -> 361.27 | 0 |
| FastAPI | 338.42 | 2,955 | 10,664.5 | 28,538.6 | 217.80 -> 221.39 -> 221.39 | 0 |
| Rails | 643.46 | 1,554 | 20,299.3 | 48,065.9 | 262.10 -> 269.75 -> 269.75 | 0 |

### Socket (WebSocket 9,984 x 64B & Raw TCP Echo, C=32)

| Server | Mode | Wall (ms) | Throughput (msg/s) | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift (TCP)** | Raw TCP | **61.34** | **162,770** | **163.1** | **428.1** | **2.37 -> 2.37 -> 2.37** | **0** |
| **uplift (WS)** | WebSocket | **80.94** | **123,351** | **200.1** | **574.6** | **2.96 -> 4.23 -> 4.41** | **0** |
| actix | WebSocket | 61.36 | 162,706 | 181.7 | 343.2 | 6.11 -> 6.11 -> 6.11 | 0 |
| nginx | TCP stream | 38.13 | 104,893 | 259.9 | 1,112.3 | 13.38 -> 14.89 -> 14.89 | 0 |
| fiber | WebSocket | 134.56 | 74,199 | 368.3 | 5,459.0 | 10.68 -> 27.81 -> 27.81 | 0 |
| Minimal API | WebSocket | 199.51 | 50,044 | 477.3 | 2,655.7 | 70.78 -> 82.40 -> 85.44 | 0 |
| express | WebSocket | 345.03 | 28,937 | 835.3 | 2,525.4 | 338.22 -> 357.84 -> 357.84 | 0 |
| FastAPI | WebSocket | 383.86 | 26,009 | 879.4 | 1,687.1 | 217.61 -> 219.07 -> 219.07 | 0 |
| Rails | WebSocket | 16,332.00 | 611 | 51,783.7 | 60,121.5 | 262.24 -> 272.53 -> 272.58 | 0 |

## Memory Footprint & Reclamation Notes

- `uplift` holds **2.4 MB to 5.0 MB** peak RSS across all 4 workers combined — **3x lower than nginx**, **17x to 25x lower than .NET Minimal API**, and **50x to 95x lower than Express, FastAPI, and Rails**.
- Because `up` reclaims per-request heap values deterministically on scope exit rather than deferring reclamation to a GC cycle, `uplift` shows minimal transient RSS growth during bursts (e.g., `2.37 -> 2.37 -> 2.37 MB` in raw TCP echo and `4.54 -> 5.01 -> 5.01 MB` across 256 MiB of file serving).

## Reproducing Benchmarks (Pure `up`)

```bash
# Build uplift server and the pure-up benchmark toolchain
up build -O3 -o benchmarks/servers/uplift/uplift_srv src/main.up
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
