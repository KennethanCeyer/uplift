# Fair Benchmark Suite

Every component of the `uplift` benchmark harness—the load generator, orchestrator, and SVG chart generator—is written in pure `up`, and every competing server implementation is included in this directory for direct inspection and reproducibility.

## Pure-up Harness

| File | Role |
| --- | --- |
| [bench_driver.up](bench_driver.up) | Multi-threaded `upflow` + `asyncio` (`epoll`) load driver supporting HTTP/1.1 Keep-Alive, static file transfers, SSE streams, RFC 6455 WebSockets, raw TCP echo, and live process-tree RSS polling via `/proc/<pid>/status`. |
| [run_benchmarks.up](run_benchmarks.up) | Launches each server in an isolated process group with 4 workers, verifies readiness via `/health`, runs all 4 workloads back-to-back, and writes [results.json](results.json). |
| [generate_charts.up](generate_charts.up) | Parses [results.json](results.json) and emits Light and Dark minimalist 2x2 log-scale comparison SVG cards under [../docs/assets/](../docs/assets/). |

## Public Server Implementations (4 Workers Each)

Every server is configured to bind `127.0.0.1` with **4 workers** and serve identical routes, JSON schemas, 64 KiB static payload, 10-event SSE stream, and echo socket:

| Server | Runtime | Source File | Concurrency Configuration |
| --- | --- | --- | --- |
| **uplift** | `up` (LLVM 18 `-O3`) | [servers/uplift/main.up](servers/uplift/main.up) | 4 `SO_REUSEPORT` `upflow` + `epoll` workers |
| **nginx** | C (nginx) | [servers/nginx/nginx.conf.tmpl](servers/nginx/nginx.conf.tmpl) | `worker_processes 4`, `epoll`, `sendfile on`, `tcp_nopush on` |
| **actix** | Rust (`actix-web` release) | [servers/actix/src/main.rs](servers/actix/src/main.rs) | `.workers(4)` |
| **fiber** | Go (`gofiber/fiber` v2) | [servers/fiber/main.go](servers/fiber/main.go) | `GOMAXPROCS=4` |
| **minimal_api** | .NET 8 Kestrel (Release) | [servers/minimal_api/Program.cs](servers/minimal_api/Program.cs) | `DOTNET_PROCESSOR_COUNT=4` |
| **express** | Node.js `cluster` + `ws` | [servers/express/server.js](servers/express/server.js) | 4 cluster worker processes |
| **fastapi** | Python `uvicorn` + `fastapi` | [servers/fastapi/app.py](servers/fastapi/app.py) | `uvicorn --workers 4` |
| **rails** | Ruby `puma` + Rack | [servers/rails/config.ru](servers/rails/config.ru) | `puma -w 4 -t 8:16` |

## Fairness Notes

1. **Identical Endpoints and Payloads**:
   - `GET /api/users/42?format=compact` (`10,000` requests, `C = 64`, HTTP/1.1 Keep-Alive)
   - `GET /static/payload_64k.bin` (`4,000` requests, `C = 32`, 64 KiB payload = 262 MB total)
   - `GET /events?count=10` (`1,000` streams, `C = 32`, 10 SSE events per stream)
   - `WS /ws` (`4,000` masked text frames, `C = 32`; `nginx` uses its native `stream` TCP module since nginx has no built-in WebSocket echo handler)
2. **nginx Static Fixture Note**: Because nginx does not execute application logic for dynamic JSON routing or SSE generation, `nginx.conf.tmpl` serves pre-rendered static files (`user42.json`, `events10.sse`) for `/api/users/*` and `/events`. All other seven frameworks dynamically route, parse parameters, and format JSON/SSE responses per request.
3. **Full Process-Tree Memory Tracking**: For multi-process servers (`nginx`, `express`, `fastapi`, `rails`), RSS is summed across the master PID and every worker descendant process using `/proc/<pid>/status` (`VmRSS`), recording baseline, peak, post-cooldown, and reclaimed memory.

## Reproducing Locally

```bash
UP_PATH=src up build -O3 -o benchmarks/servers/uplift/uplift_srv benchmarks/servers/uplift/main.up
up build -O3 -o benchmarks/bench_driver benchmarks/bench_driver.up
up build -O2 -o benchmarks/run_benchmarks benchmarks/run_benchmarks.up
up build -O2 -o benchmarks/generate_charts benchmarks/generate_charts.up

./benchmarks/run_benchmarks
./benchmarks/generate_charts
```
