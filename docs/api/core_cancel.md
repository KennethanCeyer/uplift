# Module `core.cancel`

Source: `src/core/cancel.up`

Cooperative cancellation specification with hierarchical parent-child tokens, monotonic deadlines, client-disconnect probes, and graceful shutdown draining.

## Classes

### `CancelContext`

```up
class CancelContext
```

Cooperative cancellation context combining atomic flags, monotonic deadlines, and optional client socket disconnect detection.

#### Fields

| Field | Declaration |
| --- | --- |
| `handle` | `handle: int` |
| `clientFd` | `clientFd: int` |
| `owned` | `owned: bool` |

#### `init`

```up
func init(handle: int, clientFd: int, owned: bool)
```

Wraps a native lock-free cancellation token handle.

| Parameter | Description |
| --- | --- |
| `handle` | Opaque native cancellation token handle. |
| `clientFd` | Optional peer socket descriptor for disconnect detection, or `-1`. |
| `owned` | True when this wrapper owns and should release the native handle. |

#### `trigger`

```up
func trigger()
```

Triggers cancellation immediately with the default reason.

#### `triggerWithReason`

```up
func triggerWithReason(reason: str)
```

Triggers cancellation immediately with an explicit diagnostic reason string.

| Parameter | Description |
| --- | --- |
| `reason` | Human-readable cancellation reason such as `shutdown` or `client_disconnected`. |

#### `isCancelled`

```up
func isCancelled() -> bool
```

Returns true if this context, any ancestor context, its deadline, or its linked client socket has cancelled.

**Returns:** True when execution should abort cooperatively.

#### `reason`

```up
func reason() -> str
```

Returns the active cancellation reason string, or empty string if still active.

**Returns:** Cancellation reason such as `deadline_exceeded`, `client_disconnected`, or custom reason.

#### `remainingMs`

```up
func remainingMs() -> int
```

Returns remaining milliseconds before deadline expiration, `-1` if unbounded, or `0` if expired/cancelled.

**Returns:** Remaining deadline duration in milliseconds.

#### `deriveChild`

```up
func deriveChild() -> CancelContext
```

Derives a linked child cancellation context that automatically cancels when this parent cancels.

**Returns:** Newly allocated child CancelContext linked to this parent.

#### `deriveTimeout`

```up
func deriveTimeout(timeoutMs: int) -> CancelContext
```

Derives a linked child cancellation context with an additional timeout deadline in milliseconds.

| Parameter | Description |
| --- | --- |
| `timeoutMs` | Maximum lifetime for the child context in milliseconds. |

**Returns:** Newly allocated child CancelContext with deadline bound.

#### `close`

```up
func close()
```

Releases the underlying native cancellation token idempotently (enables `with ctx as c { ... }`).

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor ensuring owned cancellation tokens are never leaked.

#### `release`

```up
func release()
```

Alias for `close()` kept for backward compatibility.

### `GracefulShutdown`

```up
class GracefulShutdown
```

Coordinates graceful server shutdown and tracks in-flight requests across multi-worker threads.

#### Fields

| Field | Declaration |
| --- | --- |
| `tokenHandle` | `tokenHandle: int` |
| `inFlightHandle` | `inFlightHandle: int` |
| `drainingHandle` | `drainingHandle: int` |

#### `init`

```up
func init()
```

Initializes a graceful shutdown coordinator backed by Sendable lock-free handles.

#### `enterRequest`

```up
func enterRequest() -> bool
```

Marks the start of an in-flight request; returns false if shutdown draining has already begun.

**Returns:** True if the request is admitted, false when draining.

#### `leaveRequest`

```up
func leaveRequest()
```

Marks completion of an in-flight request.

#### `inFlightCount`

```up
func inFlightCount() -> int
```

Returns the current count of active in-flight requests.

**Returns:** Number of active requests across all workers.

#### `initiateAndDrain`

```up
func initiateAndDrain(graceMs: int) -> bool
```

Begins draining new requests and waits up to `graceMs` milliseconds for in-flight work to finish before cancelling active tokens.

| Parameter | Description |
| --- | --- |
| `graceMs` | Maximum drain grace period in milliseconds. |

**Returns:** True if all in-flight requests drained cleanly before the grace deadline.

#### `close`

```up
func close()
```

Releases all underlying atomic and cancellation handles idempotently (enables `with GracefulShutdown() as gs { ... }`).

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor ensuring native shutdown handles are reclaimed.

#### `release`

```up
func release()
```

Alias for `close()` kept for backward compatibility.

## Functions

### `newCancelContext`

```up
func newCancelContext() -> CancelContext
```

Creates a root unbounded cancellation context.

**Returns:** New root CancelContext.

**Example:**

```up
ctx = newCancelContext()
```

### `newTimeoutContext`

```up
func newTimeoutContext(timeoutMs: int) -> CancelContext
```

Creates a root cancellation context that automatically cancels after `timeoutMs` milliseconds.

| Parameter | Description |
| --- | --- |
| `timeoutMs` | Deadline duration in milliseconds. |

**Returns:** New deadline-bounded CancelContext.

### `newRequestCancelContext`

```up
func newRequestCancelContext(parentHandle: int, timeoutMs: int, clientFd: int) -> CancelContext
```

Creates a request-scoped cancellation context linked to a server shutdown token, request deadline, and client socket.

| Parameter | Description |
| --- | --- |
| `parentHandle` | Parent server cancellation token handle. |
| `timeoutMs` | Per-request timeout in milliseconds, or `<= 0` for unbounded. |
| `clientFd` | Peer TCP socket descriptor for disconnect probing, or `-1`. |

**Returns:** New request-scoped CancelContext.

