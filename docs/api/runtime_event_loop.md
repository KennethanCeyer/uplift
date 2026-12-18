# Module `runtime.event_loop`

Source: `src/runtime/event_loop.up`

Multi-worker non-blocking asyncio reactor engine (epoll/kqueue/WSAPoll) supporting HTTP/1.1 Keep-Alive, HTTP/2 h2c multiplexing, SSE, WebSocket RFC 6455, raw TCP echo, Slowloris timeouts, and graceful drain.

## Classes

### `ConnState`

```up
class ConnState
```

Per-connection state tracked by each worker event loop (HTTP/1.1, WebSocket, or raw TCP echo).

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

Initializes a connection state record.

| Parameter | Description |
| --- | --- |
| `fd` | Client socket descriptor. |
| `mode` | Initial protocol mode (1=HTTP, 2=TCP echo, 3=WebSocket). |
| `nowMs` | Current monotonic/wall millisecond timestamp. |

## Functions

### `formatRouterTableJson`

```up
func formatRouterTableJson(router: Router, methodFilter: str) -> str
```

Formats the live Router table into a compact JSON string, optionally filtered by HTTP method.

| Parameter | Description |
| --- | --- |
| `router` | Active Router instance. |
| `methodFilter` | Optional uppercase HTTP verb filter, or empty string for all routes. |

**Returns:** JSON object string listing matched routes.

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

**Returns:** True if the TCP connection should stay open (Keep-Alive).

### `resolveMultiplexedHttpResponse`

```up
func resolveMultiplexedHttpResponse(req: HttpRequest, router: Router) -> HttpResponse
```

Resolves an HTTP/2 or HTTP/3 multiplexed request against built-in endpoints and `router`.

| Parameter | Description |
| --- | --- |
| `req` | Decoded HTTP/2 or HTTP/3 HttpRequest. |
| `router` | Configured Router instance. |

**Returns:** Populated HttpResponse ready for HPACK/QPACK framing.

### `processH2ConnectionBuffer`

```up
func processH2ConnectionBuffer(tagFd: int, sess: H2Session, rawBuf: str, router: Router, reqCounter: List<int>) -> str
```

Processes buffered RFC 9113 HTTP/2 frames on `tagFd` with flow control (`WINDOW_UPDATE`), `SETTINGS`, `PING`, `CONTINUATION`, `RST_STREAM`, and `GOAWAY`.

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

Extracts a single non-negative integer URL query parameter directly from a raw query StrSpan.

| Parameter | Description |
| --- | --- |
| `qSp` | Zero-copy StrSpan view over the query string without leading `?`. |
| `key` | Target query key to locate. |
| `fallback` | Default value when key is absent or non-numeric. |

**Returns:** Parsed non-negative integer value or `fallback`.

### `tryFastHttpGet`

```up
func tryFastHttpGet(clientFd: int, raw: str, fileCache: StaticFileCache, staticRoot: str, cancelHandle: int) -> int
```

Zero-allocation fast path for single-packet HTTP/1.1 GET requests without Upgrade/Range/If-None-Match/Last-Event-ID headers.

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

Creates the default Router populated with REST, echo, route introspection, OAuth, MCP, and static file endpoints.

| Parameter | Description |
| --- | --- |
| `hasStatic` | True when static file serving should be mounted on `/static/*filepath`. |

**Returns:** Populated Router instance.

### `processHttpChunkFull`

```up
func processHttpChunkFull(tagFd: int, chunk: str, maxBodyBytes: int, router: Router, staticRoot: str, cancelHandle: int, cancelCountHandle: int, services: WorkerServices, readBufs: Map<int,str>, h2Sessions: Map<int,H2Session>, h2ReqBox: List<int>) -> int
```

Processes a full HTTP/1.1, WebSocket upgrade, h2c upgrade, or HTTP/2 preface receive buffer for `tagFd`.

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
func admitWorkerClientFd(poller: IoPoller, wheel: ConnTimeoutWheel, cfd: int, initMode: int, nowMs: int, maxBodyBytes: int, router: Router, fileCache: StaticFileCache, staticRoot: str, cancelHandle: int, cancelCountHandle: int, services: WorkerServices, readBufs: Map<int,str>, h2Sessions: Map<int,H2Session>, h2ReqBox: List<int>, sseScratch: StrBuf) -> int
```

Admits a newly accepted client socket into `poller` and `wheel`, performing an opportunistic non-blocking HTTP read so short-lived streams complete with zero epoll overhead.

| Parameter | Description |
| --- | --- |
| `poller` | Active `IoPoller`. |
| `wheel` | Active `ConnTimeoutWheel`. |
| `cfd` | Accepted client descriptor. |
| `initMode` | Initial connection protocol mode (`1`=HTTP, `2`=TCP echo). |
| `nowMs` | Current millisecond timestamp. |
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

### `processWsEchoBuffer`

```up
func processWsEchoBuffer(tagFd: int, rawBuf: str, readBufs: Map<int,str>, wheel: ConnTimeoutWheel, countBox: List<int>) -> bool
```

Processes buffered RFC 6455 WebSocket frames on echo socket `tagFd` (handles Close, Ping->Pong, Text/Binary echo, partial frames).

| Parameter | Description |
| --- | --- |
| `tagFd` | WebSocket client socket descriptor. |
| `rawBuf` | Accumulated wire bytes. |
| `readBufs` | Worker-local partial read buffer map. |
| `wheel` | Active `ConnTimeoutWheel`. |
| `countBox` | Single-element counter incremented per echoed frame. |

**Returns:** True if the connection should close.

### `handleWorkerReadableFd`

```up
func handleWorkerReadableFd(tagFd: int, cMode: int, isDraining: bool, nowMs: int, wheel: ConnTimeoutWheel, maxBodyBytes: int, router: Router, fileCache: StaticFileCache, staticRoot: str, cancelHandle: int, cancelCountHandle: int, services: WorkerServices, readBufs: Map<int,str>, h2Sessions: Map<int,H2Session>, h2ReqBox: List<int>, sseScratch: StrBuf) -> bool
```

Handles a single readable client descriptor event inside the worker reactor across TCP echo, WebSocket, HTTP/2, and HTTP/1.1 modes.

| Parameter | Description |
| --- | --- |
| `tagFd` | Ready client socket descriptor. |
| `cMode` | Current connection protocol mode (`1`=HTTP, `2`=TCP, `3`=WS fast, `4`=WS buffered, `5`=HTTP/2). |
| `isDraining` | True when graceful drain is active. |
| `nowMs` | Current timestamp in milliseconds. |
| `wheel` | Active `ConnTimeoutWheel`. |
| `maxBodyBytes` | Maximum HTTP body size. |
| `router` | Worker Router instance. |
| `fileCache` | Worker StaticFileCache instance. |
| `staticRoot` | Static file root directory. |
| `cancelHandle` | Cancellation handle. |
| `cancelCountHandle` | Cancelled-request atomic counter handle. |
| `services` | Lazy WorkerServices container. |
| `readBufs` | Worker partial-read buffer map. |
| `h2Sessions` | Worker HTTP/2 session map. |
| `h2ReqBox` | Single-element counter box incremented with handled requests. |
| `sseScratch` | Reusable SSE scratch `StrBuf`. |

**Returns:** True if `tagFd` should be closed after this event.

### `cleanupClosedWorkerFd`

```up
func cleanupClosedWorkerFd(fd: int, readBufs: Map<int,str>, h2Sessions: Map<int,H2Session>)
```

Purges per-fd buffers and HTTP/2 session state associated with a closed descriptor.

| Parameter | Description |
| --- | --- |
| `fd` | Closed socket descriptor. |
| `readBufs` | Worker partial read buffer map. |
| `h2Sessions` | Worker HTTP/2 session map. |

### `drainFdqClients`

```up
func drainFdqClients(fdqHandle: int, poller: IoPoller, wheel: ConnTimeoutWheel, initConnMode: int, nowMs: int, maxBodyBytes: int, router: Router, fileCache: StaticFileCache, staticRoot: str, cancelHandle: int, cancelCountHandle: int, services: WorkerServices, readBufs: Map<int,str>, h2Sessions: Map<int,H2Session>, h2ReqBox: List<int>, sseScratch: StrBuf) -> int
```

Drains all pending client descriptors from lock-free `fdqHandle` and admits each into `poller` and `wheel`.

| Parameter | Description |
| --- | --- |
| `fdqHandle` | Lock-free fd handoff queue handle. |
| `poller` | Active `IoPoller`. |
| `wheel` | Active `ConnTimeoutWheel`. |
| `initConnMode` | Initial protocol mode (`1`=HTTP, `2`=TCP echo). |
| `nowMs` | Current millisecond timestamp. |
| `maxBodyBytes` | Maximum HTTP body size. |
| `router` | Worker Router instance. |
| `fileCache` | Worker StaticFileCache instance. |
| `staticRoot` | Configured static file root directory. |
| `cancelHandle` | Shared cancellation handle. |
| `cancelCountHandle` | Shared atomic cancelled-request counter handle. |
| `services` | Worker-local lazy services container. |
| `readBufs` | Worker-local partial read buffer map. |
| `h2Sessions` | Worker-local HTTP/2 session map. |
| `h2ReqBox` | Single-element counter box. |
| `sseScratch` | Reusable SSE scratch `StrBuf`. |

**Returns:** Total inline requests completed (`-1` if queue was empty).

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

Core single-threaded asyncio worker reactor supporting direct `listenFd`, lock-free `fdqHandle` handoff, and optional `sleepAtomHandle` sleep-state signaling.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `listenFd` | Non-blocking TCP listening socket descriptor, or `-1`. |
| `fdqHandle` | Lock-free fd handoff queue handle, or `0`. |
| `wakeFd` | Eventfd wakeup descriptor, or `-1`. |
| `modeVal` | Numeric TransportMode (`0`=HTTP, `1`=TCP Echo, `2`=WebSocket). |
| `maxBodyBytes` | Maximum HTTP request payload size in bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `staticRoot` | Static files directory path, or empty string. |
| `cancelHandle` | Shared Sendable cancellation token handle. |
| `reqCountHandle` | Shared Sendable atomic request counter handle. |
| `activeConnHandle` | Shared Sendable atomic active-connection gauge handle. |
| `cancelCountHandle` | Shared Sendable atomic cancelled-request counter handle. |
| `sleepAtomHandle` | Optional Sendable atomic handle set to `1` while parked, or `0`. |

**Returns:** Total requests/messages processed by this worker.

### `runWorkerCore`

```up
func runWorkerCore(workerId: int, listenFd: int, fdqHandle: int, wakeFd: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int) -> int
```

Core single-threaded asyncio worker reactor without sleep-state atomic optimization.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `listenFd` | Non-blocking TCP listening socket descriptor, or `-1`. |
| `fdqHandle` | Lock-free fd handoff queue handle, or `0`. |
| `wakeFd` | Eventfd wakeup descriptor, or `-1`. |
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

Runs a single-threaded asyncio worker loop accepting directly from a non-blocking `listenFd`.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `listenFd` | Non-blocking TCP listening socket descriptor. |
| `wakeFd` | Eventfd wakeup descriptor, or `-1`. |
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

Runs a single-threaded asyncio worker loop receiving accepted sockets from lock-free `fdqHandle`.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `fdqHandle` | Lock-free fd handoff queue handle. |
| `wakeFd` | Eventfd wakeup descriptor. |
| `modeVal` | Numeric TransportMode. |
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

Runs a queued worker loop with atomic sleep-state signaling so the acceptor skips `wakeSignal` when awake.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `fdqHandle` | Lock-free fd handoff queue handle. |
| `wakeFd` | Eventfd wakeup descriptor. |
| `sleepAtomHandle` | Shared atomic handle tracking whether this worker is parked. |
| `modeVal` | Numeric TransportMode. |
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

Runs a multi-worker `SO_REUSEPORT` reactor binding its own kernel-load-balanced listening socket on `host:port`.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `host` | Bind IPv4 address. |
| `port` | Shared bound TCP port number. |
| `backlog` | Listen backlog size. |
| `modeVal` | Numeric TransportMode. |
| `maxBodyBytes` | Maximum HTTP request payload size in bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `staticRoot` | Static files directory path, or empty string. |
| `cancelHandle` | Shared Sendable cancellation token handle. |
| `reqCountHandle` | Shared Sendable atomic request counter handle. |
| `activeConnHandle` | Shared Sendable atomic active-connection gauge handle. |
| `cancelCountHandle` | Shared Sendable atomic cancelled-request counter handle. |
| `wakeFd` | Eventfd wakeup descriptor, or `-1`. |

**Returns:** Total requests/messages processed by this worker.

### `runReusePortWorkerFull`

```up
func runReusePortWorkerFull(workerId: int, host: str, port: int, backlog: int, modeVal: int, maxBodyBytes: int, keepAliveMs: int, requestTimeoutMs: int, staticRoot: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, cancelCountHandle: int, wakeFd: int, drainingHandle: int) -> int
```

Runs a multi-worker `SO_REUSEPORT` reactor with Slowloris request timeout (`408`) and graceful drain support.

| Parameter | Description |
| --- | --- |
| `workerId` | Zero-based worker index. |
| `host` | Bind IPv4 address. |
| `port` | Shared bound TCP port number. |
| `backlog` | Listen backlog size. |
| `modeVal` | Numeric TransportMode. |
| `maxBodyBytes` | Maximum HTTP request payload size in bytes. |
| `keepAliveMs` | Idle keep-alive timeout in milliseconds. |
| `requestTimeoutMs` | Slowloris HTTP header/body completion timeout in milliseconds (`<= 0` disables). |
| `staticRoot` | Static files directory path, or empty string. |
| `cancelHandle` | Shared Sendable cancellation token handle. |
| `reqCountHandle` | Shared Sendable atomic request counter handle. |
| `activeConnHandle` | Shared Sendable atomic active-connection gauge handle. |
| `cancelCountHandle` | Shared Sendable atomic cancelled-request counter handle. |
| `wakeFd` | Eventfd wakeup descriptor, or `-1`. |
| `drainingHandle` | Shared atomic draining flag handle, or `0`. |

**Returns:** Total requests/messages processed by this worker.

