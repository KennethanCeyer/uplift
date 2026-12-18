# Module `app.worker`

Source: `src/app/worker.up`

Multi-worker `UpliftApp` non-blocking I/O reactor (`IoPoller`), HTTP/1.1 Keep-Alive, RFC 9113 flow-controlled HTTP/2 (`h2c`/`h2`), TLS 1.2/1.3 HTTPS, reverse-proxy streaming pipes, Slowloris timeouts, and graceful in-flight draining.

## Classes

### `AppWorkerState`

```up
class AppWorkerState
```

Mutable per-worker state holding active client buffers, TLS/HTTP2 sessions, reverse-proxy pipes, and timeout tracking.

#### Fields

| Field | Declaration |
| --- | --- |
| `poller` | `poller: IoPoller` |
| `engine` | `engine: AppEngine` |
| `bufs` | `bufs: Map<int,str>` |
| `connActiveMs` | `connActiveMs: Map<int,int>` |
| `connReqStartMs` | `connReqStartMs: Map<int,int>` |
| `h2Sessions` | `h2Sessions: Map<int,H2Session>` |
| `tlsConns` | `tlsConns: Map<int,TlsConn>` |
| `proxyUpToClient` | `proxyUpToClient: Map<int,int>` |
| `proxyClientToUp` | `proxyClientToUp: Map<int,int>` |
| `proxyBytesSent` | `proxyBytesSent: Map<int,int>` |
| `h2ReqBox` | `h2ReqBox: List<int>` |
| `handled` | `handled: int` |
| `reqCountHandle` | `reqCountHandle: int` |
| `activeConnHandle` | `activeConnHandle: int` |
| `drainingHandle` | `drainingHandle: int` |
| `cancelHandle` | `cancelHandle: int` |

#### `init`

```up
func init(poller: IoPoller, engine: AppEngine, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, drainingHandle: int)
```

Initializes a clean worker state bound to `poller` and `engine`.

| Parameter | Description |
| --- | --- |
| `poller` | Active `IoPoller`. |
| `engine` | Worker-local `AppEngine`. |
| `cancelHandle` | Shared cancellation token handle. |
| `reqCountHandle` | Shared atomic handled-request counter handle. |
| `activeConnHandle` | Shared atomic active-connection gauge handle. |
| `drainingHandle` | Shared atomic draining flag handle. |

#### `closeClient`

```up
func closeClient(fd: int, detached: bool)
```

Closes and cleans up all per-fd maps for client descriptor `fd`.

| Parameter | Description |
| --- | --- |
| `fd` | Client socket descriptor. |
| `detached` | True when ownership was handed off (skips `net.closeFd`). |

#### `acceptClients`

```up
func acceptClients(listenFd: int, useTlsMode: bool, tlsCtxOpt: TlsServerContext?, nowMs: int)
```

Accepts all queued incoming connections from `listenFd`, performing optional TLS handshake and ALPN `h2` setup.

| Parameter | Description |
| --- | --- |
| `listenFd` | Non-blocking listening socket descriptor. |
| `useTlsMode` | True when native TLS is enabled. |
| `tlsCtxOpt` | Active `TlsServerContext`, or `nil`. |
| `nowMs` | Current millisecond timestamp. |

#### `handleProxyUpstream`

```up
func handleProxyUpstream(upFd: int, flags: int)
```

Pumps upstream reverse-proxy socket bytes into the paired client socket and tears down both ends on EOF/error.

| Parameter | Description |
| --- | --- |
| `upFd` | Ready upstream descriptor. |
| `flags` | OS poller event flags. |

#### `handleProxyClient`

```up
func handleProxyClient(cfd: int, flags: int)
```

Detects client disconnect while streaming a reverse-proxy upstream pipe and closes both sockets cleanly.

| Parameter | Description |
| --- | --- |
| `cfd` | Ready client descriptor. |
| `flags` | OS poller event flags. |

#### `drainHttp1Buffer`

```up
func drainHttp1Buffer(tagFd: int, cur: str, isTlsFd: bool, isDraining: bool, nowMs: int) -> str
```

Parses and dispatches complete HTTP/1.1 requests (and `h2c` upgrades / proxy pipes) from buffered wire bytes `cur`.

| Parameter | Description |
| --- | --- |
| `tagFd` | Client descriptor. |
| `cur` | Accumulated unread wire bytes. |
| `isTlsFd` | True when executing over TLS. |
| `isDraining` | True when graceful shutdown drain is active. |
| `nowMs` | Current millisecond timestamp. |

**Returns:** Remaining unread bytes (or `"__CLOSE__"` / `"__DETACH__"`).

#### `handleClientReadable`

```up
func handleClientReadable(tagFd: int, isDraining: bool, nowMs: int)
```

Reads available bytes from client `tagFd` (TLS or plaintext) and dispatches HTTP/2 or HTTP/1.1 frames.

| Parameter | Description |
| --- | --- |
| `tagFd` | Ready client descriptor. |
| `isDraining` | True when graceful shutdown drain is active. |
| `nowMs` | Current millisecond timestamp. |

#### `sweepExpired`

```up
func sweepExpired(nowMs: int)
```

Evicts clients exceeding Slowloris header/body timeout (`408`) or idle Keep-Alive timeout.

| Parameter | Description |
| --- | --- |
| `nowMs` | Current millisecond timestamp. |

#### `closeAll`

```up
func closeAll()
```

Closes all remaining proxy upstream sockets and client connections during worker teardown.

## Functions

### `appWriteWire`

```up
func appWriteWire(fd: int, tlsConns: Map<int,TlsConn>, data: str) -> int
```

Writes raw bytes either over an active `TlsConn` or directly to a plaintext socket descriptor.

| Parameter | Description |
| --- | --- |
| `fd` | Plaintext socket descriptor. |
| `tlsConns` | Active per-fd TLS connection map. |
| `data` | Raw bytes to write. |

**Returns:** Bytes written, or negative on error.

### `processAppH2BufferTransport`

```up
func processAppH2BufferTransport(tagFd: int, sess: H2Session, rawBuf: str, engine: AppEngine, cancelHandle: int, reqCounter: List<int>, tlsConns: Map<int,TlsConn>) -> str
```

Processes buffered RFC 9113 HTTP/2 frames on `tagFd` (plaintext `h2c` or TLS `h2`) through `AppEngine` with full SETTINGS, HPACK dynamic table, WINDOW_UPDATE flow control, CONTINUATION, RST_STREAM, and GOAWAY handling.

| Parameter | Description |
| --- | --- |
| `tagFd` | Connected HTTP/2 client socket descriptor. |
| `sess` | Per-connection H2Session state. |
| `rawBuf` | Buffered raw bytes to parse. |
| `engine` | Worker-local AppEngine instance. |
| `cancelHandle` | Server cooperative cancellation handle. |
| `reqCounter` | Single-element counter box incremented per completed HTTP/2 stream. |
| `tlsConns` | Active TLS connection map (empty for plaintext `h2c`). |

**Returns:** Remaining unconsumed bytes (or `"__CLOSE__"` to terminate the connection).

### `processAppH2BufferImpl`

```up
func processAppH2BufferImpl(tagFd: int, sess: H2Session, rawBuf: str, engine: AppEngine, cancelHandle: int, reqCounter: List<int>) -> str
```

Processes buffered RFC 9113 HTTP/2 frames on plaintext `tagFd` through `AppEngine`.

| Parameter | Description |
| --- | --- |
| `tagFd` | Connected HTTP/2 client socket descriptor. |
| `sess` | Per-connection H2Session state. |
| `rawBuf` | Buffered raw bytes to parse. |
| `engine` | Worker-local AppEngine instance. |
| `cancelHandle` | Server cooperative cancellation handle. |
| `reqCounter` | Single-element counter box incremented per completed HTTP/2 stream. |

**Returns:** Remaining unconsumed bytes (or `"__CLOSE__"` to terminate the connection).

### `runAppWorkerLoopEx`

```up
func runAppWorkerLoopEx(listenFd: int, cfgJson: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, drainingHandle: int) -> int
```

Worker event loop executing an `AppEngine` on a non-blocking `IoPoller` with HTTP/1.1 Keep-Alive, RFC 9113 flow-controlled HTTP/2, TLS 1.2/1.3, Slowloris `408`, payload `413`, and graceful in-flight draining.

| Parameter | Description |
| --- | --- |
| `listenFd` | Listening TCP socket descriptor. |
| `cfgJson` | Serialized `UpliftApp` configuration JSON. |
| `cancelHandle` | Shared server cancellation token handle. |
| `reqCountHandle` | Shared atomic handled-request counter handle. |
| `activeConnHandle` | Shared atomic active-connection counter handle (`0` if unused). |
| `drainingHandle` | Shared atomic draining flag handle (`1` stops accepting new sockets while draining active requests), or `0`. |

**Returns:** Total requests handled by this worker.

### `runAppReusePortWorkerEx`

```up
func runAppReusePortWorkerEx(host: str, port: int, cfgJson: str, cancelHandle: int, reqCountHandle: int, activeConnHandle: int, drainingHandle: int) -> int
```

Worker wrapper opening its own `SO_REUSEPORT` listener for multi-core scaling with active connection and graceful drain tracking.

| Parameter | Description |
| --- | --- |
| `host` | Bind address. |
| `port` | Bound port. |
| `cfgJson` | Serialized `UpliftApp` configuration JSON. |
| `cancelHandle` | Shared cancellation handle. |
| `reqCountHandle` | Shared atomic request counter. |
| `activeConnHandle` | Shared atomic active-connection counter handle. |
| `drainingHandle` | Shared atomic draining flag handle. |

**Returns:** Requests handled by this worker.

