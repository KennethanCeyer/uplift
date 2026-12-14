# Cancellation Specification

Long-lived HTTP requests, Server-Sent Events streams, WebSocket sessions, and multi-worker shutdown paths require predictable, low-overhead cancellation. `uplift` implements a cooperative, lock-free cancellation specification in [src/core/cancel.up](../src/core/cancel.up) backed by atomic primitives in `up`'s runtime.

## Core Guarantees

1. **Lock-free polling**: Checking `ctx.isCancelled()` performs an atomic acquire load and optional monotonic clock comparison with zero mutexes.
2. **Hierarchical propagation**: Cancelling a parent token immediately cancels every derived child token (`deriveChild`, `deriveTimeout`). Cancelling a child token never affects its parent or sibling tokens.
3. **Monotonic deadlines**: Timeout tokens (`newTimeoutContext(ms)`, `deriveTimeout(ms)`) record a monotonic millisecond deadline and automatically transition to reason `deadline_exceeded` when expired.
4. **Peer disconnect detection**: Request-scoped tokens linked to a client socket (`newRequestCancelContext`) probe connection health with non-blocking `recv(..., MSG_PEEK | MSG_DONTWAIT)` and transition to reason `client_disconnected` when the remote peer closes the socket.
5. **Sendable across `upflow` threads**: Native cancellation handles are `int`-encoded Sendable identifiers, allowing parent shutdown tokens to propagate safely across all multi-worker `upflow` threads.

## Lifecycle Patterns

### Per-Request Timeout and Middleware Guard

Attach a request-scoped cancellation handle to `HttpRequest.cancelHandle`. `MiddlewarePipeline.runBefore` inspects cancellation before invoking route handlers and aborts with `504 Gateway Timeout` on `deadline_exceeded` or `499 Client Closed Request` on manual or peer cancellation.

```up
root = newCancelContext()
reqCtx = root.deriveTimeout(5000)
if reqCtx.isCancelled() {
    print("aborted:", reqCtx.reason())
}
reqCtx.release()
root.release()
```

### SSE Stream Cancellation

`pumpSseSideStream` (`src/protocol/sse.up`) checks both `cancel.isCancelled(cancelHandle)` and `net.peerClosed(fd)` before resuming each `side` coroutine step. If a client disconnects or the server initiates shutdown mid-stream, generation halts immediately and releases its scope without writing to a broken pipe.

### Graceful Server Shutdown and In-Flight Draining

`GracefulShutdown` (`src/core/cancel.up`) coordinates orderly termination across multi-worker pools:

1. `signal.watch` installs lock-free handlers for `SIGINT` and `SIGTERM`.
2. `initiateAndDrain(graceMs)` atomically rejects new work (`enterRequest` returns `false`) and waits for the atomic `inFlightCount()` gauge to reach zero.
3. Once drained, or when `graceMs` expires, the root cancellation token triggers (`shutdown` or `grace_period_expired`) and worker `eventfd` wake descriptors unblock all `epoll_wait` loops immediately.
