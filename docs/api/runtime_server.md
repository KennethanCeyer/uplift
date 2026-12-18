# Module `runtime.server`

Source: `src/runtime/server.up`

Multi-worker uplift server orchestrator combining SO_REUSEPORT upflow worker pools, asyncio event loops, graceful signal shutdown, and live atomic telemetry.

## Classes

### `UpliftServer`

```up
class UpliftServer
```

High-level multi-worker web and socket server orchestrator built on upflow, SO_REUSEPORT, and asyncio.

#### Fields

| Field | Declaration |
| --- | --- |
| `config` | `config: ServerConfig` |
| `modeVal` | `modeVal: int` |
| `boundPort` | `boundPort: int` |
| `primaryListenFd` | `primaryListenFd: int` |
| `cancelHandle` | `cancelHandle: int` |
| `reqCountHandle` | `reqCountHandle: int` |
| `activeConnHandle` | `activeConnHandle: int` |
| `cancelCountHandle` | `cancelCountHandle: int` |
| `drainingHandle` | `drainingHandle: int` |
| `wakeFds` | `wakeFds: List<int>` |
| `started` | `started: bool` |

#### `init`

```up
func init(config: ServerConfig, mode: TransportMode)
```

Creates an UpliftServer configured with `config` and `mode`.

| Parameter | Description |
| --- | --- |
| `config` | ServerConfig defining bind address, worker count, timeouts, and static root. |
| `mode` | TransportMode selecting HTTP/REST/SSE/WS or raw TCP Echo. |

#### `bind`

```up
func bind() -> int
```

Binds the primary non-blocking listening socket and resolves any ephemeral OS-assigned port.

**Returns:** Bound TCP port (> 0) on success, or `-1` on bind failure.

#### `stop`

```up
func stop(reason: str)
```

Triggers cooperative cancellation and wakes all worker event loops for immediate graceful shutdown.

| Parameter | Description |
| --- | --- |
| `reason` | Diagnostic shutdown reason string. |

#### `stopGraceful`

```up
func stopGraceful(graceMs: int, reason: str) -> bool
```

Waits up to `graceMs` milliseconds for active client connections to finish cleanly before triggering cooperative shutdown.
Stops accepting new connections immediately via the draining flag so in-flight requests can drain deterministically.

| Parameter | Description |
| --- | --- |
| `graceMs` | Maximum graceful drain wait duration in milliseconds. |
| `reason` | Diagnostic shutdown reason string. |

**Returns:** True if all active connections drained before `graceMs`, false if forced after deadline.

#### `stats`

```up
func stats() -> ServerStats
```

Captures a thread-safe snapshot of current server request, connection, and memory metrics.

**Returns:** ServerStats snapshot.

#### `serveBlocking`

```up
func serveBlocking(watchSignals: bool) -> int
```

Runs the server across `config.workers` parallel SO_REUSEPORT upflow worker threads until cancelled or SIGINT/SIGTERM is received.

| Parameter | Description |
| --- | --- |
| `watchSignals` | True to install POSIX SIGINT/SIGTERM graceful shutdown watchers. |

**Returns:** Total requests processed across all worker threads.

#### `close`

```up
func close()
```

Closes all listening sockets, wakeup descriptors, and atomic telemetry handles idempotently (enables `with newHttpServer(...) as srv { ... }`).

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor ensuring scalar server descriptors and atomic handles are reclaimed safely.

#### `release`

```up
func release()
```

Alias for `close()` kept for backward compatibility.

## Functions

### `newHttpServer`

```up
func newHttpServer(host: str, port: int, workers: int) -> UpliftServer
```

Convenience factory creating an HTTP/REST/SSE/WebSocket UpliftServer with automatic CPU-core worker scaling.

| Parameter | Description |
| --- | --- |
| `host` | Bind IPv4 address such as `127.0.0.1` or `0.0.0.0`. |
| `port` | Bind port number (`0` for ephemeral). |
| `workers` | Worker thread count (`<= 0` selects `os.cpuCount()`). |

**Returns:** Configured UpliftServer instance.

### `newTcpEchoServer`

```up
func newTcpEchoServer(host: str, port: int, workers: int) -> UpliftServer
```

Convenience factory creating a raw non-blocking TCP Echo UpliftServer.

| Parameter | Description |
| --- | --- |
| `host` | Bind IPv4 address. |
| `port` | Bind port number. |
| `workers` | Worker thread count (`<= 0` selects `os.cpuCount()`). |

**Returns:** Configured TCP Echo UpliftServer instance.

