# Cooperative Cancellation

`uplift` provides hierarchical cancellation tokens (`CancelContext`) and request draining (`GracefulShutdown`) backed by lock-free atomics. Use them to enforce request timeouts, stop streaming when a client disconnects, and shut down workers cleanly on `SIGINT` or `SIGTERM`.

## Scoped Lifecycles with `with`

`CancelContext` and `GracefulShutdown` implement `close()` and deterministic destructors, so nested `with` blocks clean up every token automatically in LIFO order without manual `release()` calls:

```up
import newCancelContext, GracefulShutdown from uplift.core.cancel

func handleJob() -> nil {
    with newCancelContext() as root {
        with root.deriveTimeout(250) as req {
            with req.deriveChild() as sub {
                if req.isCancelled() {
                    print("aborted: " + req.reason())
                    return
                }
            }
        }
    }
}
```

Cancelling a parent immediately cancels all child contexts. Cancelling a child leaves its parent and sibling contexts active.

## Tracking In-Flight Work with `out {}`

Combine `with GracefulShutdown()` and `out { gs.leaveRequest() }` so in-flight request counters stay balanced even when a handler returns early:

```up
import GracefulShutdown from uplift.core.cancel

func handleRequest(gs: GracefulShutdown) -> int {
    if !gs.enterRequest() {
        return 503
    }
    out {
        gs.leaveRequest()
    }
    return 200
}
```

## Cancellation Sources

| Source | Reason String | How It Triggers |
| --- | --- | --- |
| Explicit cancel | `"cancelled"` or custom text | `ctx.trigger()` or `ctx.triggerWithReason(msg)` |
| Deadline expiry | `"deadline_exceeded"` | Evaluated against monotonic nanoseconds on `isCancelled()` |
| Client disconnect | `"client_disconnected"` | Non-blocking `MSG_PEEK \| MSG_DONTWAIT` socket probe via `net.peerClosed(fd)` |
| Graceful shutdown | `"shutdown"` | Signal watcher or `srv.stop("shutdown")` triggers root token and wakes workers |

## Graceful Shutdown Flow

1. `SIGINT`/`SIGTERM` or `srv.stop()` triggers the server root cancellation token.
2. Each worker's `eventfd` wakeup descriptor is signaled so idle `epoll_wait` calls unblock immediately.
3. Workers stop accepting new sockets, return `503 Service Unavailable` for cancelled requests, close active sockets cleanly, and join via `down`.

See the runnable example in [examples/06_cancellation.up](../../examples/06_cancellation.up).

## API Reference

- Module Reference: [docs/api/core_cancel.md](../api/core_cancel.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
