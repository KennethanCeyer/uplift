# Benchmark Guide

This directory documents the reproducible multi-protocol benchmark suite comparing `uplift` against `nginx`, `actix-web`, `fiber`, `.NET Minimal API`, `express`, `FastAPI`, and `Rails`.

## Fairness Rules

Every contender follows identical rules so throughput, latency, and memory numbers remain directly comparable:

1. **Identical concurrency and worker counts**: Every multi-worker server runs with **4 workers** on `127.0.0.1`.
2. **Fresh process per scenario**: Each scenario launches a fresh server process and waits for `/health` to return `200 OK` so baseline, peak, and post-cooldown RSS measurements are never contaminated by earlier workloads.
3. **Verified payloads**: The compiled Go load driver (`benchmarks/bench_driver.go`) verifies HTTP `200` status codes, exact 65,536-byte file payloads, 10-event SSE streams, and 64-byte WebSocket/TCP echo payloads on every request and counts any mismatch as an error. All published results recorded **0 errors**.
4. **Full process-tree RSS tracking**: Resident set size is summed across the parent process and every child worker process via `/proc/<pid>/status` (`VmRSS`) every 15 ms during load, followed by a 1,200 ms idle cooldown period to measure post-load memory reclamation.
5. **Release compiler profiles**: `uplift` (`up build -O3`), `actix-web` (`cargo build --release`), `fiber` (`go build`), `Minimal API` (`dotnet build -c Release`), `nginx` (`1.26.2` `-O2` with `epoll` and `sendfile on`), `express` (Node 24 cluster), `FastAPI` (`uvicorn --workers 4`), `Rails` (`RAILS_ENV=production`, Puma 4 workers).

## Scenarios

| Scenario | Endpoint / Transport | Workload |
| --- | --- | --- |
| **REST API** | `GET /api/users/42?format=compact` | 10,000 requests, 64 concurrent Keep-Alive clients |
| **File Serving** | `GET /static/payload_64k.bin` | 4,000 requests x 64 KiB (256 MiB total), 32 concurrent Keep-Alive clients |
| **SSE** | `GET /events?count=10` | 1,000 streams x 10 SSE events (10,000 events), 32 concurrent clients |
| **Socket** | `/ws` (RFC 6455) and raw TCP echo | 9,984 framed 64-byte round-trips across 32 persistent connections |

## Reproducing the Benchmarks

Build the load driver and run all servers sequentially:

```bash
cd benchmarks
go build -o bench_driver bench_driver.go
python3 run_benchmarks.py
python3 generate_charts.py
```

Raw structured output is written to `benchmarks/results.json`, and flat monochrome Light/Dark SVG charts are regenerated into `docs/assets/bench_throughput_*.svg` and `docs/assets/bench_memory_*.svg`.
