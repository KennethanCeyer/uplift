# Asyncio & Multi-Worker Scaling

`uplift` scales across CPU cores using `upflow` worker threads, non-blocking `asyncio` (`epoll` / `WSAPoll`) reactors, and lock-free round-robin connection dispatch.

## How Multi-Worker Dispatch Works

1. The primary thread binds a non-blocking listening socket via `net.listenReuse(host, port, backlog)`.
2. `UpliftServer.serveBlocking` spawns one `upflow` worker per configured core (`--workers N`).
3. A non-blocking acceptor dispatches incoming descriptors round-robin across per-worker `asyncio.fdq` queues with batched `eventfd` wakeups. This guarantees an exact `1/N` connection split across workers, preventing persistent WebSocket and TCP sockets from skewing onto one core.
4. Inside each worker, an independent `asyncio` loop multiplexes active sockets, keep-alive reads, zero-alloc WebSocket/TCP echo paths, and idle connection sweeps.

```up
import os
import newHttpServer from uplift.runtime.server

with newHttpServer("127.0.0.1", 8080, os.cpuCount()) as srv {
    srv.bind()
    srv.serveBlocking(true)
}
```

## Per-Request Memory Reclamation

`up` reclaims scope-local heap values deterministically at block exit with no tracing garbage collector. `uplift` isolates each HTTP read/dispatch turn inside a lexical `{ ... }` block so parsed headers, temporary strings, and response objects are freed immediately before the next event runs.

## Server Configuration Options

Set fields on `srv.config` before calling `srv.bind()`:

| Field | Default | Purpose |
| --- | --- | --- |
| `host` | `"127.0.0.1"` | Bind IPv4 address |
| `port` | `8080` | TCP port (`0` selects an ephemeral port) |
| `workers` | `4` | Number of `upflow` worker threads |
| `backlog` | `1024` | Kernel `listen()` queue depth |
| `keepAliveTimeoutMs` | `30000` | Idle Keep-Alive sweep timeout |
| `maxBodyBytes` | `1048576` | Maximum HTTP request body size |
| `staticRoot` | `""` | Root directory for zero-copy `/static/*` serving |

## Live Telemetry

Read lock-free server counters safely across workers at any time:

```up
stats = srv.stats()
print("reqs=" + str(stats.totalRequests) + " active=" + str(stats.activeConnections))
```

See [examples/01_hello_rest.up](../../examples/01_hello_rest.up) for a complete runnable server.

## API Reference

- Module Reference: [docs/api/runtime_server.md](../api/runtime_server.md) and [docs/api/runtime_event_loop.md](../api/runtime_event_loop.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
