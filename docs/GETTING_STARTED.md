# Getting Started

This guide walks through building `uplift`, starting a multi-worker server, exercising each protocol endpoint, and running the test and documentation quality gates.

## Prerequisites

- The `up` compiler (`up >= 0.1`, LLVM 18 backend) available on `PATH`
- Linux (`epoll`, `SO_REUSEPORT`, `sendfile`) or Windows (`x86_64-windows-gnu` cross-compile target via `WSAPoll`)

Verify your `up` installation:

```bash
up --version
```

## 1. Build the Server

Compile the standalone native binary with LLVM `-O3`:

```bash
up build -O3 -o uplift src/main.up
```

## 2. Start Multi-Worker HTTP Mode

Launch 4 `SO_REUSEPORT` `asyncio` workers serving REST, SSE, WebSockets, and static files:

```bash
./uplift serve --host 127.0.0.1 --port 8080 --workers 4 --static ./docs
```

## 3. Send Requests

Exercise each built-in endpoint from a second terminal:

```bash
# Health check
curl -s http://127.0.0.1:8080/health

# Parameterized REST JSON endpoint
curl -s "http://127.0.0.1:8080/api/users/42?format=compact"

# Zero-copy static file download
curl -i http://127.0.0.1:8080/static/ARCHITECTURE.md

# Server-Sent Events stream (5 events)
curl -N "http://127.0.0.1:8080/events?count=5"
```

Press `Ctrl+C` (`SIGINT`) to trigger cooperative cancellation and drain active connections.

## 4. Run Tests, Linter, and Docs

```bash
up test --coverage tests/
up lint src/ tests/ examples/
up doc src/ -o docs/api --single docs/REFERENCE.md --check --min-coverage 95
```

## Next Steps

- Browse runnable programs in [examples/README.md](../examples/README.md).
- Read [Routing & Middleware](./guides/routing_and_middleware.md) to structure HTTP routes and pipelines.
- Read [Asyncio & Multi-Worker](./guides/async_and_workers.md) to tune worker pools and memory reclamation.
- Inspect the generated API reference in [docs/REFERENCE.md](./REFERENCE.md).
