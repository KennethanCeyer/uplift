# Architecture

`uplift` follows a five-layer Clean Architecture where inner layers define pure value types and protocol codecs with zero dependency on sockets or OS runtimes.

## Dependency Graph

```mermaid
flowchart TD
    CLI["CLI Entrypoint (src/main.up)"] --> RT["Runtime Layer (src/runtime/)"]
    RT --> MW["Middleware Layer (src/middleware/)"]
    RT --> ROU["Routing Layer (src/routing/)"]
    RT --> PRO["Protocol Layer (src/protocol/)"]
    MW --> PRO
    MW --> CORE["Core Layer (src/core/)"]
    ROU --> CORE
    PRO --> CORE
```

## Layer Responsibilities

| Layer | Directory | Modules | Responsibility |
| --- | --- | --- | --- |
| Core | `src/core/` | `types.up`, `extensions.up`, `cancel.up` | Configuration models, telemetry records, `str`/`int` receiver extensions, lock-free hierarchical cancellation |
| Protocol | `src/protocol/` | `http_parser.up`, `http_codec.up`, `sse.up`, `socket.up` | Zero-copy `StrSpan` HTTP/1.1 parser, `writev2` response builder, `side` SSE generator, RFC 6455 WebSocket + UDP codecs |
| Routing | `src/routing/` | `router.up` | O(1) static route map, `:param` / `*wildcard` segment matcher, 405 detection, `RouteGroup`, `upquery` introspection |
| Middleware | `src/middleware/` | `middleware.up` | CORS, security headers, request IDs, body limits, fixed-window `RateLimiter`, `upquery` request telemetry |
| Runtime | `src/runtime/` | `static_files.up`, `event_loop.up`, `server.up` | Kernel `sendfile(2)` static serving, `asyncio` (`epoll`/`WSAPoll`) worker loop, `SO_REUSEPORT` `upflow` server orchestrator |

## Idiomatic `up` Features Used

- **Zero-copy `StrSpan` (`readN`)**: Request lines, headers, query parameters, and URL segments are sliced without intermediate heap copies, verified statically by `up`'s borrow checker.
- **Type receiver functions (`func T.m`)**: `src/core/extensions.up` extends `str` and `int` with `.mimeType()`, `.jsonEscape()`, `.urlDecode()`, `.isSafeRelPath()`, and `.httpStatusText()`.
- **Stackful `side` coroutines**: `src/protocol/sse.up` yields SSE frames lazily on demand without buffering full event streams in memory.
- **Native `upflow` parallelism**: `UpliftServer` launches one `SO_REUSEPORT` worker per core and joins workers cleanly on shutdown.
- **Declarative `upquery`**: `Router` and `MiddlewarePipeline` filter and sort route metadata and request telemetry natively.
- **Lexical scope reclamation**: Each request turn executes inside a bounded lexical scope `{ ... }` so temporary allocations are freed synchronously without GC pauses.

## Cross-Platform Runtime Layer

`up` compiles `uplift` through LLVM 18 with platform-specific runtime shims:

- **Linux (`x86_64-linux-gnu`)**: `epoll`, `eventfd`, `SO_REUSEPORT`, `writev`, and `sendfile(2)`.
- **Windows (`x86_64-windows-gnu`)**: Winsock2, `WSAPoll`, and portable vectored/buffered file transfer shims in `up/runtime/14_win_compat.ll`.
