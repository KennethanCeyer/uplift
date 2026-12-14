# Asyncio & Multi-Worker Scaling

`uplift` scales across CPU cores with a share-nothing `SO_REUSEPORT` reactor model built on `up`'s `upflow` threads and non-blocking `asyncio` (`epoll` / `WSAPoll`) event loops.

## Architecture

1. The primary process binds a non-blocking listening socket via `net.listenReuse(host, port, backlog)`.
2. `UpliftServer.serveBlocking` spawns one `upflow` worker per configured core (`--workers N`).
3. Each additional worker binds its own `SO_REUSEPORT` socket on the same port so the kernel load-balances incoming connections directly across workers without an accept lock.
4. Inside each worker, an independent `asyncio` loop multiplexes accepted connections, keep-alive reads, idle sweeps, and an `eventfd` wakeup handle for instant shutdown.

```up
import os
import newHttpServer from runtime.server

srv = newHttpServer("127.0.0.1", 8080, os.cpuCount())
port = srv.bind()
srv.serveBlocking(true)
srv.release()
```

## Per-Request Memory Reclamation

`up` reclaims scope-local heap values deterministically at block exit without a tracing garbage collector. `uplift` wraps each client read/dispatch turn inside a tight lexical block `{ ... }` inside `src/runtime/event_loop.up`, so temporary request structs, parsed header maps, and response buffers are reclaimed immediately before the worker advances to the next socket event.

## Configuration Knobs

Configure `ServerConfig` fields before calling `srv.bind()`:

| Field | Default | Purpose |
| --- | --- | --- |
| `host` | `"127.0.0.1"` | Bind IPv4 address |
| `port` | `8080` | TCP port (`0` selects an ephemeral port) |
| `workers` | `4` | Number of `SO_REUSEPORT` `upflow` workers |
| `backlog` | `1024` | Kernel `listen()` queue depth |
| `idleTimeoutMs` | `30000` | Idle Keep-Alive connection sweep timeout |
| `maxBodyBytes` | `1048576` | Maximum HTTP request body size |
| `staticRoot` | `""` | Root directory for zero-copy `/static/*` serving |

## Live Telemetry

`UpliftServer` tracks request counts, active connections, and cancelled requests using lock-free `atomic` counters shared safely across `upflow` threads:

```up
stats = srv.stats()
print("reqs=" + str(stats.requestsTotal) + " active=" + str(stats.activeConns))
```

See [examples/01_hello_rest.up](../../examples/01_hello_rest.up) for a complete runnable server.

## API Reference

- Module Reference: [docs/api/runtime_server.md](../api/runtime_server.md) and [docs/api/runtime_event_loop.md](../api/runtime_event_loop.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
