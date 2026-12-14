# Module `runtime.event_loop`

Source: `src/runtime/event_loop.up`

Non-blocking asyncio (epoll) multi-protocol worker reactor handling HTTP/1.1 Keep-Alive, REST JSON, zero-copy sendfile static files, side-coroutine SSE streaming, WebSockets, and raw TCP echo.

## Classes

### `ConnState`

```up
class ConnState
```

Per-connection state tracked by a single-threaded asyncio worker event loop.

#### Fields

| Field | Declaration |
| --- | --- |
| `fd` | `fd: int` |
| `mode` | `mode: int` |
| `readBuf` | `readBuf: str` |
| `lastActiveMs` | `lastActiveMs: int` |
| `requestsHandled` | `requestsHandled: int` |

#### `init`

```up
func init(fd: int, mode: int, nowMs: int)
```

Initializes per-connection reactor state.

| Parameter | Description |
| --- | --- |
| `fd` | Accepted client socket descriptor. |
| `mode` | Connection protocol mode (0=HTTP, 1=TCP Echo, 2=WebSocket). |
| `nowMs` | Current monotonic millisecond timestamp. |

## Functions

### `formatRouterTableJson`

```up
func formatRouterTableJson(router: Router, methodFilter: str) -> str
```

Formats registered routes from `router` into a compact JSON string (used by `/api/routes` and MCP).

| Parameter | Description |
| --- | --- |
| `router` | Configured Router instance. |
| `methodFilter` | Optional HTTP verb filter (empty for all). |

**Returns:** Serialized JSON routes object.

### `dispatchHttpRequestFull`

```up
func dispatchHttpRequestFull(clientFd: int, req: HttpRequest, router: Router, staticRoot: str, cancelHandle: int, reqCountHandle: int, cancelCountHandle: int, oauthProv: OAuth2Provider, mcpSrv: McpServer) -> bool
```

Built-in high-performance handler dispatcher supporting REST JSON, OAuth 2.0 / JWT, MCP, SSE side streams, static zero-copy files, OpenAPI `/docs`, and health checks.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `req` | Parsed HTTP request with route parameters populated. |
| `router` | Configured Router instance. |
| `staticRoot` | Static file root directory (empty if disabled). |
| `cancelHandle` | Server/request cooperative cancellation token handle. |
| `reqCountHandle` | Shared atomic request counter handle. |
| `cancelCountHandle` | Shared atomic cancelled-request counter handle. |
| `oauthProv` | Worker-local OAuth2Provider handling JWT/OAuth endpoints. |
| `mcpSrv` | Worker-local McpServer handling Streamable HTTP `POST /mcp`. |

**Returns:** True if the TCP connection should stay open (Keep-Alive), false if it should be closed.

### `dispatchHttpRequest`

```up
func dispatchHttpRequest(clientFd: int, req: HttpRequest, router: Router, staticRoot: str, cancelHandle: int, reqCountHandle: int, cancelCountHandle: int) -> bool
```

Convenience wrapper preserving the 7-argument HTTP dispatcher signature with default OAuth 2.0 and MCP services.

### `fastQueryParam`

```up
func fastQueryParam(qSp: StrSpan, key: str, fallback: str) -> str
```

Extracts a single URL query parameter value from a raw query StrSpan without allocating a map.

| Parameter | Description |
| --- | --- |
| `qSp` | Zero-copy StrSpan view over the query string without leading `?`. |
| `key` | Target query key to locate. |
| `fallback` | Default value when key is absent. |

**Returns:** Raw parameter value string or `fallback`.

### `tryFastHttpGet`

```up
func tryFastHttpGet(clientFd: int, raw: str, fileCache: StaticFileCache, staticRoot: str, cancelHandle: int) -> int
```

Zero-allocation fast path for single-packet HTTP/1.1 GET requests without Upgrade/Range/If-None-Match/Last-Event-ID headers.
Returns `1` (handled, keep-alive), `2` (handled, close connection), or `0` (not eligible; fall through to full parser).

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `raw` | Single-packet receive buffer. |
| `fileCache` | Worker-local StaticFileCache instance. |
| `staticRoot` | Configured static file root directory. |
| `cancelHandle` | Server cooperative cancellation handle. |

**Returns:** `0` to fall back, `1` if handled and keep-alive, `2` if handled and close.

### `buildDefaultRouter`

```up
func buildDefaultRouter(hasStatic: bool) -> Router
```

Creates the default Router populated with REST, echo, route introspection, and static file endpoints.

| Parameter | Description |
| --- | --- |
| `hasStatic` | True when static file serving should be mounted on `/static/*filepath`. |

**Returns:** Populated Router instance.

### `runAsyncWorkerLoop`

```up
func runAsyncWorkerLoop(workerId: int, listenFd: int, wakeFd: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int) -> int
```

Runs a single-threaded non-blocking asyncio (epoll) event-loop worker until cancelled.
Every incoming request executes inside a tight lexical scope so all temporary heap memory is reclaimed synchronously.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `listenFd` | Non-blocking TCP listening socket descriptor (`SO_REUSEPORT` or shared). |
| `wakeFd` | Eventfd wakeup descriptor for instant shutdown notification, or `-1`. |
| `modeVal` | Numeric TransportMode (`0`=HTTP, `1`=TCP Echo, `2`=WebSocket). |
| `maxBodyBytes` | Maximum HTTP request payload size in bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `staticRoot` | Static files directory path, or empty string. |
| `cancelHandle` | Shared Sendable cancellation token handle. |
| `reqCountHandle` | Shared Sendable atomic request counter handle. |
| `activeConnHandle` | Shared Sendable atomic active-connection gauge handle. |
| `cancelCountHandle` | Shared Sendable atomic cancelled-request counter handle. |

**Returns:** Total requests/messages processed by this worker.

### `runReusePortWorker`

```up
func runReusePortWorker(workerId: int, host: str, port: int, backlog: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int, wakeFd: int) -> int
```

Launches a dedicated SO_REUSEPORT listener on `host:port` inside an upflow worker thread and runs its asyncio loop.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `host` | Bind IPv4 address. |
| `port` | Bound TCP port number (must be > 0 when using SO_REUSEPORT). |
| `backlog` | Socket listen backlog size. |
| `modeVal` | TransportMode integer value. |
| `maxBodyBytes` | Maximum permitted HTTP payload bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `staticRoot` | Static file serving root directory. |
| `cancelHandle` | Shared cancellation token handle. |
| `reqCountHandle` | Shared atomic total-requests handle. |
| `activeConnHandle` | Shared atomic active-connections handle. |
| `cancelCountHandle` | Shared atomic cancelled-requests handle. |
| `wakeFd` | Shared wakeup eventfd handle, or `-1`. |

**Returns:** Total requests processed by this worker thread.

