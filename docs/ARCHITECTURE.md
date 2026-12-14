# Architecture Guide

`uplift` follows a layered Clean Architecture designed specifically for `up`'s scope-based deterministic memory model and LLVM 18 native code generation. Every layer depends strictly inward toward `src/core/`, keeping protocol parsing, routing, middleware, and OS I/O independently testable.

## Layer Overview

```text
  src/main.up (CLI entrypoint)
       |
       v
  src/runtime/  (server.up, event_loop.up, static_files.up)
       |
       +---> src/middleware/  (middleware.up)
       +---> src/routing/     (router.up)
       +---> src/protocol/    (http_parser.up, http_codec.up, sse.up, socket.up)
                    |
                    v
              src/core/       (types.up, cancel.up, extensions.up)
```

Each layer avoids circular references and isolates OS-specific system calls inside `up`'s cross-platform runtime (`runtime/15_net_async.ll` and `runtime/14_win_compat.ll`).

## Multi-Worker Asyncio Concurrency Model

Rather than sharing a single accept queue protected by a mutex, `uplift` spawns `N` worker threads via `up`'s native M:N `upflow` scheduler (`src/runtime/server.up`). Each worker opens its own non-blocking listening socket with `SO_REUSEPORT`, `SO_REUSEADDR`, and `TCP_NODELAY`, then enters an independent `asyncio` (`epoll`) event loop (`src/runtime/event_loop.up`):

1. **Kernel connection distribution**: Linux distributes incoming TCP connections directly across worker sockets without cross-thread lock contention.
2. **Thread-local scope isolation**: Each `upflow` worker owns a thread-local allocation table. Every incoming request executes inside a tight `{ ... }` block so temporary headers, parameter maps, and JSON payloads are reclaimed synchronously when the response finishes.
3. **Sub-millisecond shutdown wakeup**: Each worker registers an `eventfd` wakeup descriptor alongside its listening socket. Calling `server.stop(reason)` triggers the lock-free cancellation token and signals every `eventfd`, waking idle workers immediately without waiting for poll timeouts.

## Zero-Copy I/O Pipeline

`uplift` eliminates redundant memory copies along the entire request and response path:

- **Receive path**: `net.readFd` reads into a 64 KiB thread-local scratch buffer (`@up_g_net_rx_buf`), avoiding any heap allocation when a non-blocking socket returns `EAGAIN` or `EOF`.
- **HTTP/1.1 parsing**: `parseHttpRequest` (`src/protocol/http_parser.up`) wraps the raw buffer in a zero-copy `StrSpan` (`raw.readN(0, len(raw))`) and locates delimiters with `memchr`-backed `indexOfByte`, comparing methods and headers via `eqStr` and `eqIgnoreCase` before materializing only the strings required by the handler.
- **Scatter-gather responses**: `HttpResponse.writeToFd` and `fastWriteJson` (`src/protocol/http_codec.up`) emit the HTTP header block and body payload through a single `writev(2)` syscall (`net.writev2Fd`), eliminating string concatenation copies.
- **Kernel static file transfer**: `serveStaticFileZeroCopy` (`src/runtime/static_files.up`) transmits static assets directly from kernel page cache to the client socket via `sendfile(2)` (`net.sendFileFd`), supporting `ETag` (`304 Not Modified`), `Range` (`206 Partial Content`), `HEAD`, and path-traversal jailing while keeping HTTP/1.1 Keep-Alive connections open.

## Native `up` Features in Production Paths

- **Stackful `side` coroutines (`src/protocol/sse.up`)**: `sseEventGenerator` and `chunkedPayloadGenerator` run as cooperative stackful coroutines that yield one SSE or chunked frame per `down` step, keeping memory flat regardless of stream length.
- **Type `receiver` extensions (`src/core/extensions.up`)**: `str.normalizePath`, `str.eqIgnoreAsciiCase`, `str.jsonEscape`, `StrSpan.trimAscii`, `StrSpan.eqIgnoreCase`, `list<RouteMeta>.byMethod`, and `list<RequestRecord>.slowest` keep call sites concise without wrapper allocations.
- **Declarative `upquery` (`src/routing/router.up`, `src/middleware/middleware.up`)**: Route introspection (`/api/routes?method=GET`) and slow/error request analytics compile directly to inline native loops.

## Cross-Platform Strategy

`up` maps POSIX socket, threading, and event-loop symbols onto Win32 and Winsock2 (`-lkernel32 -lws2_32`) through `runtime/14_win_compat.ll`. Building `uplift` for Windows requires only `--target x86_64-windows-gnu`, producing a self-contained native PE32+ executable with zero C runtime source files.
