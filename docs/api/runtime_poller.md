# Module `runtime.poller`

Source: `src/runtime/poller.up`

Cross-platform I/O event poller (`epoll` on Linux, `kqueue` on macOS, `WSAPoll` on Windows) and connection timeout wheel for idle Keep-Alive and Slowloris (`408`) eviction.

## Classes

### `IoPoller`

```up
class IoPoller
```

Reusable OS-abstracted reactor poller wrapping `asyncio.loopNew`/`loopAdd`/`loopDel`/`loopWait`/`loopClose` (`epoll`/`kqueue`/`WSAPoll`).

#### Fields

| Field | Declaration |
| --- | --- |
| `loopId` | `loopId: int` |
| `closed` | `closed: bool` |

#### `init`

```up
func init(maxEvents: int)
```

Initializes a new OS event loop poller with capacity `maxEvents`.

| Parameter | Description |
| --- | --- |
| `maxEvents` | Maximum events returned per `poll()` syscall (e.g. `256` or `512`). |

#### `isOpen`

```up
func isOpen() -> bool
```

Returns true if the underlying OS event poller was successfully created and remains open.

**Returns:** True if open.

#### `add`

```up
func add(fd: int, flags: int)
```

Registers a socket or wakeup descriptor for readability notifications (`flags = 1`) tagged with `fd`.

| Parameter | Description |
| --- | --- |
| `fd` | File descriptor to watch. |
| `flags` | Event interest bitmask (`1` = readable). |

#### `remove`

```up
func remove(fd: int)
```

Removes a descriptor from the OS event poller.

| Parameter | Description |
| --- | --- |
| `fd` | File descriptor to unwatch. |

#### `poll`

```up
func poll(timeoutMs: int) -> int
```

Blocks until at least one watched descriptor becomes ready or `timeoutMs` elapses.

| Parameter | Description |
| --- | --- |
| `timeoutMs` | Poll timeout in milliseconds (`0` for non-blocking hot poll). |

**Returns:** Number of ready events available via `eventTag`/`eventFlags`.

#### `eventTag`

```up
func eventTag(idx: int) -> int
```

Returns the tagged descriptor for ready event index `idx`.

| Parameter | Description |
| --- | --- |
| `idx` | Zero-based ready event index. |

**Returns:** Registered descriptor tag.

#### `eventFlags`

```up
func eventFlags(idx: int) -> int
```

Returns the event bitmask (`1`=readable, `4`=error/hangup) for ready event index `idx`.

| Parameter | Description |
| --- | --- |
| `idx` | Zero-based ready event index. |

**Returns:** OS event flags bitmask.

#### `close`

```up
func close()
```

Releases the underlying OS event loop handle idempotently.

#### `deinit`

```up
func deinit()
```

Deterministic destructor ensuring OS poller handles never leak.

### `ConnTimeoutWheel`

```up
class ConnTimeoutWheel
```

Per-worker connection state and timeout wheel managing active descriptors, Slowloris header/body deadlines, and idle Keep-Alive sweeps.

#### Fields

| Field | Declaration |
| --- | --- |
| `fdModes` | `fdModes: List<int>` |
| `fdActiveMs` | `fdActiveMs: List<int>` |
| `activeFds` | `activeFds: List<int>` |
| `reqStartMs` | `reqStartMs: Map<int,int>` |
| `keepAliveMs` | `keepAliveMs: int` |
| `requestTimeoutMs` | `requestTimeoutMs: int` |
| `sweepIntervalMs` | `sweepIntervalMs: int` |
| `lastSweepMs` | `lastSweepMs: int` |
| `activeConnHandle` | `activeConnHandle: int` |

#### `init`

```up
func init(keepAliveMs: int, requestTimeoutMs: int, nowMs: int, activeConnHandle: int)
```

Initializes a connection timeout wheel for a single event-loop worker.

| Parameter | Description |
| --- | --- |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds (`0` disables). |
| `requestTimeoutMs` | Slowloris partial header/body timeout in milliseconds (`0` disables). |
| `nowMs` | Current monotonic/wall timestamp in milliseconds. |
| `activeConnHandle` | Optional shared atomic gauge handle for active connections (`0` if unused). |

#### `track`

```up
func track(poller: IoPoller, cfd: int, initMode: int, nowMs: int)
```

Registers an accepted client descriptor into both `poller` and this timeout wheel.

| Parameter | Description |
| --- | --- |
| `poller` | Active `IoPoller` instance. |
| `cfd` | Accepted client socket descriptor. |
| `initMode` | Protocol mode (`1`=HTTP, `2`=TCP echo, `3`=WS, `5`=HTTP/2). |
| `nowMs` | Current timestamp in milliseconds. |

#### `modeOf`

```up
func modeOf(fd: int) -> int
```

Returns the active protocol mode for `fd` (`0` if untracked or closed).

| Parameter | Description |
| --- | --- |
| `fd` | Client socket descriptor. |

**Returns:** Protocol mode integer.

#### `setMode`

```up
func setMode(fd: int, mode: int)
```

Updates the protocol mode for tracked descriptor `fd`.

| Parameter | Description |
| --- | --- |
| `fd` | Client socket descriptor. |
| `mode` | New protocol mode. |

#### `touch`

```up
func touch(fd: int, nowMs: int)
```

Updates the last-activity timestamp for `fd`.

| Parameter | Description |
| --- | --- |
| `fd` | Client socket descriptor. |
| `nowMs` | Current timestamp in milliseconds. |

#### `markPartialRequest`

```up
func markPartialRequest(fd: int, nowMs: int)
```

Marks the start of an incomplete HTTP request on `fd` for Slowloris timeout tracking.

| Parameter | Description |
| --- | --- |
| `fd` | Client socket descriptor. |
| `nowMs` | Timestamp when first partial bytes arrived. |

#### `clearPartialRequest`

```up
func clearPartialRequest(fd: int)
```

Clears Slowloris partial-request tracking once a request completes or upgrades.

| Parameter | Description |
| --- | --- |
| `fd` | Client socket descriptor. |

#### `closeFd`

```up
func closeFd(poller: IoPoller, fd: int)
```

Removes `fd` from `poller`, closes the OS socket, clears timeout state, and decrements active connection gauge.

| Parameter | Description |
| --- | --- |
| `poller` | Active `IoPoller`. |
| `fd` | Client socket descriptor to close. |

#### `sweepExpired`

```up
func sweepExpired(poller: IoPoller, nowMs: int, cancelCountHandle: int) -> List<int>
```

Sweeps expired Slowloris (`408 Request Timeout`) and idle Keep-Alive connections if `sweepIntervalMs` has elapsed.
Returns list of expired file descriptors so the caller can purge associated read buffers / H2 / TLS maps.

| Parameter | Description |
| --- | --- |
| `poller` | Active `IoPoller`. |
| `nowMs` | Current timestamp in milliseconds. |
| `cancelCountHandle` | Optional atomic counter incremented on `408` evictions. |

**Returns:** List of closed client descriptors.

#### `closeAll`

```up
func closeAll(poller: IoPoller)
```

Closes all remaining tracked client descriptors during worker shutdown.

| Parameter | Description |
| --- | --- |
| `poller` | Active `IoPoller`. |

## Functions

### `ensurePollerFdCapacity`

```up
func ensurePollerFdCapacity(modes: List<int>, activeMs: List<int>, fd: int)
```

Ensures dense per-fd parallel arrays have capacity for `fd`.

| Parameter | Description |
| --- | --- |
| `modes` | Per-fd protocol mode array. |
| `activeMs` | Per-fd last activity timestamp array. |
| `fd` | Target file descriptor index. |

