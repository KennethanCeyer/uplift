# Module `runtime.http_dispatch`

Source: `src/runtime/http_dispatch.up`

HTTP/1.1 & HTTP/2 request dispatchers, zero-allocation GET fast path, built-in OAuth/MCP handlers, and flow-controlled HTTP/2 frame processor.

## Classes

### `WorkerServices`

```up
class WorkerServices
```

Worker-local lazy container for optional OAuth 2.0 and MCP services so benchmark/HTTP workers allocate zero overhead until accessed.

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

Initializes an empty lazy service holder without constructing provider maps.

#### `getOAuth`

```up
func getOAuth() -> OAuth2Provider
```

Returns the lazily-initialized default OAuth2Provider on first OAuth route access.

**Returns:** Worker-local OAuth2Provider instance.

#### `getMcp`

```up
func getMcp(router: Router) -> McpServer
```

Returns the lazily-initialized built-in MCP server on first `/mcp` request.

| Parameter | Description |
| --- | --- |
| `router` | Active Router instance inspected by MCP `list_routes` tool. |

**Returns:** Worker-local McpServer instance.

## Functions

### `formatRouterTableJsonImpl`

```up
func formatRouterTableJsonImpl(router: Router, methodFilter: str) -> str
```

Formats the live Router table into a compact JSON string, optionally filtered by HTTP method.

| Parameter | Description |
| --- | --- |
| `router` | Active Router instance. |
| `methodFilter` | Optional uppercase HTTP verb filter, or empty string for all routes. |

**Returns:** JSON object string listing matched routes.

### `dispatchBuiltInOAuth`

```up
func dispatchBuiltInOAuth(clientFd: int, req: HttpRequest, hid: int, services: WorkerServices) -> bool
```

Dispatches built-in OAuth 2.0 and JWT endpoints (`hid` 106..111) onto `clientFd`.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `req` | Parsed HTTP request. |
| `hid` | Matched built-in handler ID (`106..111`). |
| `services` | Worker-local lazy services container. |

**Returns:** True if Keep-Alive connection should remain open.

### `dispatchHttpRequestLazyImpl`

```up
func dispatchHttpRequestLazyImpl(clientFd: int, req: HttpRequest, router: Router, staticRoot: str, cancelHandle: int, reqCountHandle: int, cancelCountHandle: int, services: WorkerServices) -> bool
```

Built-in high-performance handler dispatcher with lazy worker-local OAuth 2.0 and MCP initialization.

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

### `resolveMultiplexedHttpResponseImpl`

```up
func resolveMultiplexedHttpResponseImpl(req: HttpRequest, router: Router) -> HttpResponse
```

Resolves an HTTP/2 or HTTP/3 multiplexed request against built-in endpoints and `router`, returning a ready HttpResponse.

| Parameter | Description |
| --- | --- |
| `req` | Decoded HTTP/2 or HTTP/3 HttpRequest. |
| `router` | Configured Router instance. |

**Returns:** Populated HttpResponse ready for HPACK/QPACK framing.

### `processH2ConnectionBufferImpl`

```up
func processH2ConnectionBufferImpl(tagFd: int, sess: H2Session, rawBuf: str, router: Router, reqCounter: List<int>) -> str
```

Processes buffered RFC 9113 HTTP/2 frames on `tagFd` with full SETTINGS, HPACK dynamic table, WINDOW_UPDATE flow control, CONTINUATION, RST_STREAM, and GOAWAY handling.

| Parameter | Description |
| --- | --- |
| `tagFd` | Connected HTTP/2 client socket descriptor. |
| `sess` | Per-connection H2Session state. |
| `rawBuf` | Buffered raw bytes to parse. |
| `router` | Configured Router instance. |
| `reqCounter` | Single-element counter box incremented per completed HTTP/2 stream. |

**Returns:** Remaining unconsumed bytes (or `"__CLOSE__"` to terminate the connection).

### `fastQueryParamImpl`

```up
func fastQueryParamImpl(qSp: StrSpan, key: str, fallback: str) -> str
```

Extracts a single URL query parameter value from a raw query StrSpan without allocating a map.

| Parameter | Description |
| --- | --- |
| `qSp` | Zero-copy StrSpan view over the query string without leading `?`. |
| `key` | Target query key to locate. |
| `fallback` | Default value when key is absent. |

**Returns:** Raw parameter value string or `fallback`.

### `fastQueryParamIntImpl`

```up
func fastQueryParamIntImpl(qSp: StrSpan, key: str, fallback: int) -> int
```

Extracts a single non-negative integer URL query parameter directly from a raw query StrSpan without allocating a string.

| Parameter | Description |
| --- | --- |
| `qSp` | Zero-copy StrSpan view over the query string without leading `?`. |
| `key` | Target query key to locate. |
| `fallback` | Default value when key is absent or non-numeric. |

**Returns:** Parsed non-negative integer value or `fallback`.

### `tryFastHttpGetWithBufImpl`

```up
func tryFastHttpGetWithBufImpl(clientFd: int, raw: str, fileCache: StaticFileCache, staticRoot: str, cancelHandle: int, sseScratch: StrBuf) -> int
```

Zero-allocation fast path for single-packet HTTP/1.1 GET requests using a reusable worker-local scratch `StrBuf` for SSE framing.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `raw` | Single-packet receive buffer. |
| `fileCache` | Worker-local StaticFileCache instance. |
| `staticRoot` | Configured static file root directory. |
| `cancelHandle` | Server cooperative cancellation handle. |
| `sseScratch` | Reusable worker-local `StrBuf` cleared and filled for batched SSE frame output. |

**Returns:** `0` to fall back, `1` if handled and keep-alive, `2` if handled and close.

### `buildDefaultRouterImpl`

```up
func buildDefaultRouterImpl(hasStatic: bool) -> Router
```

Creates the default Router populated with REST, echo, route introspection, OAuth, MCP, and static file endpoints.

| Parameter | Description |
| --- | --- |
| `hasStatic` | True when static file serving should be mounted on `/static/*filepath`. |

**Returns:** Populated Router instance.

