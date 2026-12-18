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

### `WorkerServices`

```up
class WorkerServices
```

Lazy worker-local container for OAuth 2.0 / JWT and MCP services so non-auth/TCP/WS workers pay zero startup memory or CPU.

#### Fields

| Field | Declaration |
| --- | --- |
| `oauthReady` | `oauthReady: bool` |
| `mcpReady` | `mcpReady: bool` |
| `oauthProv` | `oauthProv: OAuth2Provider?` |
| `mcpSrv` | `mcpSrv: McpServer?` |

#### `init`

```up
func init()
```

Initializes an empty lazy service container.

#### `getOAuth`

```up
func getOAuth() -> OAuth2Provider
```

Returns the worker-local `OAuth2Provider`, creating it lazily on first auth/JWT request.

**Returns:** Initialized `OAuth2Provider`.

#### `getMcp`

```up
func getMcp(router: Router) -> McpServer
```

Returns the worker-local `McpServer`, creating it lazily on first `POST /mcp` request.

| Parameter | Description |
| --- | --- |
| `router` | Configured Router instance for route introspection resources. |

**Returns:** Initialized `McpServer`.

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

### `ensureFdCapacity`

```up
func ensureFdCapacity(modes: List<int>, activeMs: List<int>, fd: int)
```

Ensures O(1) fd-indexed state arrays can address descriptor `fd`.

| Parameter | Description |
| --- | --- |
| `modes` | Per-fd protocol mode table (`0`=unused, `1`=HTTP, `2`=TCP, `3`=WS). |
| `activeMs` | Per-fd last activity millisecond table. |
| `fd` | File descriptor index to accommodate. |

### `registerWorkerClientFd`

```up
func registerWorkerClientFd(loopId: int, cfd: int, initMode: int, nowMs: int, fdModes: List<int>, fdActiveMs: List<int>, activeFds: List<int>, activeConnHandle: int)
```

Registers an accepted client descriptor into a worker's epoll loop and O(1) fd state tables.

| Parameter | Description |
| --- | --- |
| `loopId` | Worker asyncio epoll handle. |
| `cfd` | Accepted non-blocking client descriptor. |
| `initMode` | Protocol mode (`1`=HTTP, `2`=TCP, `3`=WS). |
| `nowMs` | Current monotonic millisecond timestamp. |
| `fdModes` | Per-fd mode table. |
| `fdActiveMs` | Per-fd activity timestamp table. |
| `activeFds` | Compact list of open client fds for timeout sweep and teardown. |
| `activeConnHandle` | Shared atomic active-connection gauge handle. |

### `dispatchHttpRequestLazy`

```up
func dispatchHttpRequestLazy(clientFd: int, req: HttpRequest, router: Router, staticRoot: str, cancelHandle: int, reqCountHandle: int, cancelCountHandle: int, services: WorkerServices) -> bool
```

Built-in high-performance handler dispatcher supporting REST JSON, lazy OAuth 2.0 / JWT, lazy MCP, SSE side streams, static zero-copy files, OpenAPI `/docs`, and health checks.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `req` | Parsed HTTP request with route parameters populated. |
| `router` | Configured Router instance. |
| `staticRoot` | Static file root directory (empty if disabled). |
| `cancelHandle` | Server/request cooperative cancellation token handle. |
| `reqCountHandle` | Shared atomic request counter handle. |
| `cancelCountHandle` | Shared atomic cancelled-request counter handle. |
| `services` | Lazy worker-local `WorkerServices` container. |

**Returns:** True if the TCP connection should stay open (Keep-Alive), false if it should be closed.

### `dispatchHttpRequestFull`

```up
func dispatchHttpRequestFull(clientFd: int, req: HttpRequest, router: Router, staticRoot: str, cancelHandle: int, reqCountHandle: int, cancelCountHandle: int, oauthProv: OAuth2Provider, mcpSrv: McpServer) -> bool
```

Built-in high-performance handler dispatcher accepting explicit OAuth 2.0 and MCP service instances.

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

### `resolveMultiplexedHttpResponse`

```up
func resolveMultiplexedHttpResponse(req: HttpRequest, router: Router) -> HttpResponse
```

Resolves an HttpRequest into an HttpResponse for HTTP/2 multiplexed streams and HTTP/3 request streams.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HttpRequest (`HTTP/2.0` or `HTTP/3.0`). |
| `router` | Configured Router instance. |

**Returns:** Populated HttpResponse ready for HPACK/QPACK framing.

### `processH2ConnectionBuffer`

```up
func processH2ConnectionBuffer(tagFd: int, sess: H2Session, rawBuf: str, router: Router, reqCounter: List<int>) -> str
```

Processes buffered RFC 9113 HTTP/2 frames on `tagFd`, replying to SETTINGS/PING/WINDOW_UPDATE and dispatching completed streams.

| Parameter | Description |
| --- | --- |
| `tagFd` | Connected HTTP/2 client socket descriptor. |
| `sess` | Per-connection H2Session state. |
| `rawBuf` | Buffered raw bytes to parse. |
| `router` | Configured Router instance. |
| `reqCounter` | Single-element counter box incremented per completed HTTP/2 stream. |

**Returns:** Remaining unconsumed bytes (or `"__CLOSE__"` to terminate the connection).

### `dispatchHttpRequest`

```up
func dispatchHttpRequest(clientFd: int, req: HttpRequest, router: Router, staticRoot: str, cancelHandle: int, reqCountHandle: int, cancelCountHandle: int) -> bool
```

Convenience wrapper preserving the 7-argument HTTP dispatcher signature with lazy default OAuth 2.0 and MCP services.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `req` | Parsed HTTP request. |
| `router` | Configured Router instance. |
| `staticRoot` | Static file root directory. |
| `cancelHandle` | Server cooperative cancellation handle. |
| `reqCountHandle` | Shared atomic request counter handle. |
| `cancelCountHandle` | Shared atomic cancelled-request counter handle. |

**Returns:** True if Keep-Alive connection should remain open.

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

### `fastQueryParamInt`

```up
func fastQueryParamInt(qSp: StrSpan, key: str, fallback: int) -> int
```

Extracts a single non-negative integer URL query parameter directly from a raw query StrSpan without allocating a string.

| Parameter | Description |
| --- | --- |
| `qSp` | Zero-copy StrSpan view over the query string without leading `?`. |
| `key` | Target query key to locate. |
| `fallback` | Default value when key is absent or non-numeric. |

**Returns:** Parsed non-negative integer value or `fallback`.

### `tryFastHttpGetWithBuf`

```up
func tryFastHttpGetWithBuf(clientFd: int, raw: str, fileCache: StaticFileCache, staticRoot: str, cancelHandle: int, sseScratch: StrBuf) -> int
```

Zero-allocation fast path for single-packet HTTP/1.1 GET requests using a reusable worker-local scratch `StrBuf` for SSE framing.
Returns `1` (handled, keep-alive), `2` (handled, close connection), or `0` (not eligible; fall through to full parser).

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `raw` | Single-packet receive buffer. |
| `fileCache` | Worker-local StaticFileCache instance. |
| `staticRoot` | Configured static file root directory. |
| `cancelHandle` | Server cooperative cancellation handle. |
| `sseScratch` | Reusable worker-local `StrBuf` cleared and filled for batched SSE frame output. |

**Returns:** `0` to fall back, `1` if handled and keep-alive, `2` if handled and close.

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

### `processHttpChunkFull`

```up
func processHttpChunkFull(tagFd: int, chunk: str, maxBodyBytes: int, router: Router, staticRoot: str, cancelHandle: int, cancelCountHandle: int, services: WorkerServices, readBufs: Map<int,str>, h2Sessions: Map<int,H2Session>, h2ReqBox: List<int>) -> int
```

Processes a full HTTP/1.1, WebSocket upgrade, h2c upgrade, or HTTP/2 preface receive buffer for `tagFd`.
Returns the next connection mode (`1` HTTP, `3` WebSocket, `5` HTTP/2) or `-1` when the connection should be closed.

| Parameter | Description |
| --- | --- |
| `tagFd` | Client socket descriptor. |
| `chunk` | Newly received bytes. |
| `maxBodyBytes` | Maximum allowed HTTP body size in bytes. |
| `router` | Configured Router instance. |
| `staticRoot` | Configured static file root directory. |
| `cancelHandle` | Server cooperative cancellation handle. |
| `cancelCountHandle` | Shared atomic cancelled-request counter handle. |
| `services` | Worker-local lazy services container. |
| `readBufs` | Worker-local partial read buffer map. |
| `h2Sessions` | Worker-local HTTP/2 session map. |
| `h2ReqBox` | Single-element counter box incremented with handled requests. |

**Returns:** Next connection mode (`1`, `3`, `5`) or `-1` to close.

### `admitWorkerClientFd`

```up
func admitWorkerClientFd(loopId: int, cfd: int, initMode: int, nowMs: int, fdModes: List<int>, fdActiveMs: List<int>, activeFds: List<int>, activeConnHandle: int, maxBodyBytes: int, router: Router, fileCache: StaticFileCache, staticRoot: str, cancelHandle: int, cancelCountHandle: int, services: WorkerServices, readBufs: Map<int,str>, h2Sessions: Map<int,H2Session>, h2ReqBox: List<int>, sseScratch: StrBuf) -> int
```

Admits a newly accepted/popped client socket into the worker loop, performing an opportunistic non-blocking read in HTTP mode so short-lived requests (such as bounded SSE streams) complete without epoll registration overhead.

| Parameter | Description |
| --- | --- |
| `loopId` | Active asyncio loop handle. |
| `cfd` | Newly accepted client socket descriptor. |
| `initMode` | Initial connection protocol mode (`1` HTTP, `2` TCP echo). |
| `nowMs` | Current monotonic millisecond timestamp. |
| `fdModes` | Per-fd mode table. |
| `fdActiveMs` | Per-fd last-activity timestamp table. |
| `activeFds` | Active fd list for idle sweeps. |
| `activeConnHandle` | Shared atomic active-connections handle. |
| `maxBodyBytes` | Maximum allowed HTTP body size. |
| `router` | Worker Router instance. |
| `fileCache` | Worker StaticFileCache instance. |
| `staticRoot` | Configured static file root directory. |
| `cancelHandle` | Shared cancellation handle. |
| `cancelCountHandle` | Shared atomic cancelled-request counter handle. |
| `services` | Worker-local lazy services container. |
| `readBufs` | Worker-local partial read buffer map. |
| `h2Sessions` | Worker-local HTTP/2 session map. |
| `h2ReqBox` | Single-element counter box incremented with handled requests. |
| `sseScratch` | Reusable worker-local `StrBuf` for SSE framing. |

**Returns:** Number of requests completed inline during admission.

### `runWorkerCoreFull`

```up
func runWorkerCoreFull(workerId: int, listenFd: int, fdqHandle: int, wakeFd: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, requestTimeoutMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int, sleepAtomHandle: int, drainingHandle: int) -> int
```

Core single-threaded asyncio worker reactor supporting direct `listenFd`, lock-free `fdqHandle` handoff, Slowloris header/body timeout (`408`), payload limit (`413`), and graceful in-flight draining.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `listenFd` | Non-blocking TCP listening socket descriptor, or `-1` when receiving fds from `fdqHandle`. |
| `fdqHandle` | Lock-free fd handoff queue handle from `asyncio.fdqNew`, or `0` when accepting directly. |
| `wakeFd` | Eventfd wakeup descriptor for instant connection handoff and shutdown notification, or `-1`. |
| `modeVal` | Numeric TransportMode (`0`=HTTP, `1`=TCP Echo, `2`=WebSocket). |
| `maxBodyBytes` | Maximum HTTP request payload size in bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `requestTimeoutMs` | Slowloris HTTP header/body completion timeout in milliseconds (`<= 0` disables). |
| `staticRoot` | Static files directory path, or empty string. |
| `cancelHandle` | Shared Sendable cancellation token handle. |
| `reqCountHandle` | Shared Sendable atomic request counter handle. |
| `activeConnHandle` | Shared Sendable atomic active-connection gauge handle. |
| `cancelCountHandle` | Shared Sendable atomic cancelled-request counter handle. |
| `sleepAtomHandle` | Optional Sendable atomic handle set to `1` while parked in `loopWait`, or `0`. |
| `drainingHandle` | Shared atomic draining flag (`1` stops accepting new sockets while draining in-flight requests), or `0`. |

**Returns:** Total requests/messages processed by this worker.

### `runWorkerCoreEx`

```up
func runWorkerCoreEx(workerId: int, listenFd: int, fdqHandle: int, wakeFd: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int, sleepAtomHandle: int) -> int
```

Core single-threaded asyncio worker reactor supporting direct `listenFd`, lock-free `fdqHandle` handoff, and optional `sleepAtomHandle` sleep-state signaling to elide redundant wakeup syscalls.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `listenFd` | Non-blocking TCP listening socket descriptor, or `-1` when receiving fds from `fdqHandle`. |
| `fdqHandle` | Lock-free fd handoff queue handle from `asyncio.fdqNew`, or `0` when accepting directly. |
| `wakeFd` | Eventfd wakeup descriptor for instant connection handoff and shutdown notification, or `-1`. |
| `modeVal` | Numeric TransportMode (`0`=HTTP, `1`=TCP Echo, `2`=WebSocket). |
| `maxBodyBytes` | Maximum HTTP request payload size in bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `staticRoot` | Static files directory path, or empty string. |
| `cancelHandle` | Shared Sendable cancellation token handle. |
| `reqCountHandle` | Shared Sendable atomic request counter handle. |
| `activeConnHandle` | Shared Sendable atomic active-connection gauge handle. |
| `cancelCountHandle` | Shared Sendable atomic cancelled-request counter handle. |
| `sleepAtomHandle` | Optional Sendable atomic handle set to `1` while parked in `loopWait`, or `0`. |

**Returns:** Total requests/messages processed by this worker.

### `runWorkerCore`

```up
func runWorkerCore(workerId: int, listenFd: int, fdqHandle: int, wakeFd: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int) -> int
```

Core single-threaded asyncio (epoll) event-loop worker supporting both direct-accept listeners (`listenFd >= 0`) and round-robin acceptor fd queues (`fdqHandle != 0`), with O(1) fd tables and zero-alloc TCP/WebSocket fast paths.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `listenFd` | Non-blocking TCP listening socket descriptor, or `-1` when receiving fds from `fdqHandle`. |
| `fdqHandle` | Lock-free fd handoff queue handle from `asyncio.fdqNew`, or `0` when accepting directly. |
| `wakeFd` | Eventfd wakeup descriptor for instant connection handoff and shutdown notification, or `-1`. |
| `modeVal` | Numeric TransportMode (`0`=HTTP, `1`=TCP Echo, `2`=WebSocket). |
| `maxBodyBytes` | Maximum HTTP request payload size in bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `staticRoot` | Static files directory path, or empty string. |
| `cancelHandle` | Shared Sendable cancellation token handle. |
| `reqCountHandle` | Shared Sendable atomic request counter handle. |
| `activeConnHandle` | Shared Sendable atomic active-connection gauge handle. |
| `cancelCountHandle` | Shared Sendable atomic cancelled-request counter handle. |

**Returns:** Total requests/messages processed by this worker.

### `runAsyncWorkerLoop`

```up
func runAsyncWorkerLoop(workerId: int, listenFd: int, wakeFd: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int) -> int
```

Runs a single-threaded non-blocking asyncio (epoll) event-loop worker bound directly to `listenFd` until cancelled.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `listenFd` | Non-blocking TCP listening socket descriptor. |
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

### `runQueuedWorkerLoop`

```up
func runQueuedWorkerLoop(workerId: int, fdqHandle: int, wakeFd: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int) -> int
```

Runs a worker loop receiving round-robin accepted client descriptors from `fdqHandle` and waking via `wakeFd`.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `fdqHandle` | Lock-free fd handoff queue handle created by `asyncio.fdqNew`. |
| `wakeFd` | Eventfd wakeup descriptor signalled when new fds arrive or on shutdown. |
| `modeVal` | Numeric TransportMode (`0`=HTTP, `1`=TCP Echo, `2`=WebSocket). |
| `maxBodyBytes` | Maximum HTTP request payload size in bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `staticRoot` | Static files directory path, or empty string. |
| `cancelHandle` | Shared Sendable cancellation token handle. |
| `reqCountHandle` | Shared Sendable atomic request counter handle. |
| `activeConnHandle` | Shared Sendable atomic active-connection gauge handle. |
| `cancelCountHandle` | Shared Sendable atomic cancelled-request counter handle. |

**Returns:** Total requests/messages processed by this worker.

### `runQueuedWorkerLoopEx`

```up
func runQueuedWorkerLoopEx(workerId: int, fdqHandle: int, wakeFd: int, sleepAtomHandle: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int) -> int
```

Runs a queued worker loop with an atomic sleep-state indicator so the acceptor only signals `wakeFd` when parked.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `fdqHandle` | Lock-free fd handoff queue handle created by `asyncio.fdqNew`. |
| `wakeFd` | Eventfd wakeup descriptor signalled when new fds arrive or on shutdown. |
| `sleepAtomHandle` | Sendable atomic handle storing `1` when parked in `loopWait`, `0` when active. |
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

### `runReusePortWorkerFull`

```up
func runReusePortWorkerFull(workerId: int, host: str, port: int, backlog: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, requestTimeoutMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int, wakeFd: int, drainingHandle: int) -> int
```

Launches a dedicated SO_REUSEPORT worker loop with explicit Slowloris request timeout and graceful draining handle.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `host` | Bind IPv4 address. |
| `port` | Bound TCP port number. |
| `backlog` | Socket listen backlog size. |
| `modeVal` | TransportMode integer value. |
| `maxBodyBytes` | Maximum permitted HTTP payload bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `requestTimeoutMs` | Slowloris HTTP header/body completion timeout in milliseconds. |
| `staticRoot` | Static file serving root directory. |
| `cancelHandle` | Shared cancellation token handle. |
| `reqCountHandle` | Shared atomic total-requests handle. |
| `activeConnHandle` | Shared atomic active-connections handle. |
| `cancelCountHandle` | Shared atomic cancelled-requests handle. |
| `wakeFd` | Shared wakeup eventfd handle, or `-1`. |
| `drainingHandle` | Shared atomic draining flag handle, or `0`. |

**Returns:** Total requests processed by this worker thread.

