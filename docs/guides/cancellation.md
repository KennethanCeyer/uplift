# Cooperative Cancellation

`uplift` implements a lock-free hierarchical cancellation model (`src/core/cancel.up` backed by `@up_ctok_*` in `up`'s runtime) covering request timeouts, client disconnects, and graceful server shutdown.

## Token Hierarchy

Cancellation tokens form a parent-child tree:

- **Root token**: owned by `UpliftServer`; triggered on `SIGINT`/`SIGTERM` or `srv.stop(reason)`.
- **Request token**: derived from the root token via `deriveChild()` or `deriveTimeout(ms)`.
- **Sub-task token**: derived from a request token for SSE pumps, downstream calls, or middleware checks.

Cancelling a parent atomically marks all descendants cancelled. Cancelling a child does not affect its parent or sibling tokens.

```up
import newCancelContext from core.cancel

root = newCancelContext()
req = root.deriveTimeout(250)
sub = req.deriveChild()

if req.isCancelled() {
    print("aborted: " + req.reason())
}

sub.release()
req.release()
root.release()
```

## Cancellation Sources

| Source | Reason String | How It Triggers |
| --- | --- | --- |
| Explicit cancel | `"cancelled"` or custom string | `ctx.trigger()` / `ctx.triggerWithReason(msg)` |
| Deadline expiry | `"deadline_exceeded"` | Checked lazily against monotonic nanoseconds on `isCancelled()` |
| Client disconnect | `"client_disconnected"` | Non-blocking `MSG_PEEK \| MSG_DONTWAIT` probe via `net.peerClosed(fd)` |
| Graceful shutdown | `"shutdown"` | Signal handler or `srv.stop("shutdown")` triggers root token and wakes `eventfd` |

## Graceful Shutdown Flow

1. `SIGINT`/`SIGTERM` (or `srv.stop()`) triggers the server root cancellation handle.
2. Each worker's `eventfd` wakeup descriptor is signalled (`asyncio.wakeSignal`) so idle `epoll_wait` calls unblock immediately rather than waiting for timeout expiry.
3. Workers stop accepting new sockets, return `503 Service Unavailable` to in-flight cancelled handlers, close active connections cleanly, and join via `down`.

See the runnable example in [examples/06_cancellation.up](../../examples/06_cancellation.up).

## API Reference

- Module Reference: [docs/api/core_cancel.md](../api/core_cancel.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
