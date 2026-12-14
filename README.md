<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/logo_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./docs/assets/logo_light.svg">
    <img src="./docs/assets/logo_light.svg" alt="uplift logo" width="460">
  </picture>
</p>

<p align="center">
  Zero-copy, multi-worker async web and socket server framework written in <strong>up</strong>.
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/demo_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./docs/assets/demo_light.svg">
    <img src="./docs/assets/demo_light.svg" alt="uplift terminal demo" width="820">
  </picture>
</p>

`uplift` compiles to a native LLVM 18 binary with no garbage collector and no C runtime wrapper. It combines `up`'s `SO_REUSEPORT` `upflow` workers, non-blocking `asyncio` event loops, zero-copy `StrSpan` views, vectored `writev2`, kernel `sendfile(2)`, stackful `side` SSE coroutines, `upquery` introspection, and lock-free hierarchical cancellation.

## Guides

[Getting Started](./docs/GETTING_STARTED.md) ·
[Routing & Middleware](./docs/guides/routing_and_middleware.md) ·
[Asyncio & Workers](./docs/guides/async_and_workers.md) ·
[Zero-Copy Files](./docs/guides/zero_copy_files.md) ·
[SSE & Sockets](./docs/guides/sse_and_sockets.md) ·
[Cancellation](./docs/guides/cancellation.md) ·
[Architecture](./docs/ARCHITECTURE.md) ·
[Examples](./examples/README.md) ·
[API Reference](./docs/REFERENCE.md)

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
curl -N "http://127.0.0.1:8080/events?count=5"
```

See [docs/GETTING_STARTED.md](./docs/GETTING_STARTED.md) and [examples/README.md](./examples/README.md) for step-by-step walkthroughs.

## Benchmarks

Measured against `nginx`, `actix-web`, `fiber`, `.NET Minimal API`, `express`, `FastAPI`, and `Rails` (4 workers each, 0 errors across all scenarios) using a 100% pure-`up` toolchain (`bench_driver.up`, `run_benchmarks.up`, `generate_charts.up`).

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
| **uplift** | **88.85** | **112,543** | **552.9** | **1,540.4** | **2.38 -> 4.27 -> 4.27** | **0** |
| nginx | 95.53 | 104,676 | 601.5 | 929.6 | 14.01 -> 14.80 -> 14.80 | 0 |
| actix | 78.39 | 127,570 | 484.8 | 968.2 | 4.60 -> 6.01 -> 6.01 | 0 |
| fiber | 74.93 | 133,461 | 466.3 | 4,427.4 | 9.48 -> 19.15 -> 19.35 | 0 |
| Minimal API | 240.75 | 41,537 | 1,511.9 | 6,994.6 | 69.06 -> 89.51 -> 93.30 | 0 |
| express | 416.67 | 24,000 | 2,648.5 | 7,249.9 | 339.34 -> 408.48 -> 406.85 | 0 |
| Rails | 5,832.70 | 1,714 | 37,234.0 | 64,358.7 | 262.68 -> 271.46 -> 271.46 | 0 |
| FastAPI | 8,214.28 | 1,217 | 52,237.4 | 60,331.0 | 217.94 -> 218.77 -> 218.77 | 0 |

</details>

<details>
<summary><strong>File Serving</strong> (4,000 x 64 KiB static payload, C=32)</summary>

| Server | Wall (ms) | Req/s | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **uplift** | **340.68** | **11,741** | **2,660.9** | **5,815.9** | **4.54 -> 5.01 -> 5.01** | **0** |
| nginx | 369.69 | 10,820 | 2,655.7 | 5,829.0 | 13.09 -> 14.54 -> 14.54 | 0 |
| actix | 158.93 | 25,168 | 1,250.3 | 3,276.6 | 5.94 -> 6.74 -> 6.74 | 0 |
| Minimal API | 436.29 | 9,168 | 3,381.1 | 7,930.8 | 69.77 -> 87.15 -> 90.01 | 0 |
| express | 800.42 | 4,997 | 6,304.7 | 14,928.0 | 342.56 -> 387.62 -> 385.15 | 0 |
| Rails | 1,637.23 | 2,443 | 13,002.2 | 31,502.5 | 265.91 -> 353.26 -> 353.48 | 0 |
| FastAPI | 2,465.43 | 1,622 | 19,594.3 | 56,496.2 | 218.79 -> 239.31 -> 239.31 | 0 |
| fiber | 6,626.78 | 604 | 52,789.0 | 60,235.5 | 11.06 -> 21.56 -> 21.56 | 0 |

</details>

<details>
<summary><strong>Server-Sent Events (SSE)</strong> (1,000 streams x 10 events, C=32)</summary>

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

</details>

<details>
<summary><strong>Socket</strong> (WebSocket 9,984 x 64B echo & Raw TCP, C=32)</summary>

| Server | Mode | Wall (ms) | Msg/s | Avg Lat (us) | p99 Lat (us) | Base -> Peak -> Post RSS (MB) | Errors |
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

</details>

Full methodology and pure-`up` reproduction steps are in [docs/BENCHMARKS.md](./docs/BENCHMARKS.md).

## Quality Gates & Cross-Platform Builds

```bash
# Tests + coverage gate (>= 90%)
up test --coverage tests/

# Static linter (0 issues across src, tests, examples, and benchmark tools)
up lint src/ tests/ examples/ benchmarks/bench_driver.up benchmarks/run_benchmarks.up benchmarks/generate_charts.up

# Reference documentation generation + coverage gate
up doc src/ -o docs/api --single docs/REFERENCE.md --check --min-coverage 95

# Cross-compile Windows PE32+ executable
up build -O2 --target x86_64-windows-gnu -o uplift.exe src/main.up
```

## License

MIT
