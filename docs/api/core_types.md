# Module `core.types`

Source: `src/core/types.up`

Core domain types, protocol enumerations, server configuration, and metrics models for uplift.

## Enums

### `HttpMethod`

```up
enum HttpMethod
```

Standard HTTP/1.1 request methods supported by uplift routers and handlers.

| Variant | Value |
| --- | --- |
| `Get` | `Get = 0` |
| `Post` | `Post = 1` |
| `Put` | `Put = 2` |
| `Delete` | `Delete = 3` |
| `Patch` | `Patch = 4` |
| `Head` | `Head = 5` |
| `Options` | `Options = 6` |
| `Unknown` | `Unknown = 7` |

### `HttpStatus`

```up
enum HttpStatus
```

Standard HTTP response status codes with symbolic names.

| Variant | Value |
| --- | --- |
| `Ok` | `Ok = 200` |
| `Created` | `Created = 201` |
| `Accepted` | `Accepted = 202` |
| `NoContent` | `NoContent = 204` |
| `PartialContent` | `PartialContent = 206` |
| `MovedPermanently` | `MovedPermanently = 301` |
| `Found` | `Found = 302` |
| `NotModified` | `NotModified = 304` |
| `BadRequest` | `BadRequest = 400` |
| `Unauthorized` | `Unauthorized = 401` |
| `Forbidden` | `Forbidden = 403` |
| `NotFound` | `NotFound = 404` |
| `MethodNotAllowed` | `MethodNotAllowed = 405` |
| `RequestTimeout` | `RequestTimeout = 408` |
| `Conflict` | `Conflict = 409` |
| `PayloadTooLarge` | `PayloadTooLarge = 413` |
| `RangeNotSatisfiable` | `RangeNotSatisfiable = 416` |
| `UnprocessableEntity` | `UnprocessableEntity = 422` |
| `TooManyRequests` | `TooManyRequests = 429` |
| `RequestHeaderFieldsTooLarge` | `RequestHeaderFieldsTooLarge = 431` |
| `ClientClosedRequest` | `ClientClosedRequest = 499` |
| `InternalServerError` | `InternalServerError = 500` |
| `NotImplemented` | `NotImplemented = 501` |
| `ServiceUnavailable` | `ServiceUnavailable = 503` |
| `GatewayTimeout` | `GatewayTimeout = 504` |

### `TransportMode`

```up
enum TransportMode
```

Transport mode served by an uplift worker reactor.

| Variant | Value |
| --- | --- |
| `Http` | `Http = 0` |
| `TcpEcho` | `TcpEcho = 1` |
| `WebSocket` | `WebSocket = 2` |
| `Udp` | `Udp = 3` |

## Classes

### `ServerConfig`

```up
class ServerConfig
```

Immutable runtime configuration for an uplift server instance.

#### Fields

| Field | Declaration |
| --- | --- |
| `host` | `host: str` |
| `port` | `port: int` |
| `workers` | `workers: int` |
| `backlog` | `backlog: int` |
| `maxConnections` | `maxConnections: int` |
| `readBufferBytes` | `readBufferBytes: int` |
| `maxBodyBytes` | `maxBodyBytes: int` |
| `keepAliveTimeoutMs` | `keepAliveTimeoutMs: int` |
| `requestTimeoutMs` | `requestTimeoutMs: int` |
| `shutdownGraceMs` | `shutdownGraceMs: int` |
| `enableKeepAlive` | `enableKeepAlive: bool` |
| `enableReusePort` | `enableReusePort: bool` |
| `enableHttp2` | `enableHttp2: bool` |
| `enableHttp3` | `enableHttp3: bool` |
| `http3Port` | `http3Port: int` |
| `staticRoot` | `staticRoot: str` |
| `tlsCertFile` | `tlsCertFile: str` |
| `tlsKeyFile` | `tlsKeyFile: str` |
| `tlsCaFile` | `tlsCaFile: str` |
| `tlsMinVersion` | `tlsMinVersion: str` |
| `corsOrigin` | `corsOrigin: str` |

#### `init`

```up
func init(host: str, port: int, workers: int)
```

Initializes a server configuration with production-ready defaults.

| Parameter | Description |
| --- | --- |
| `host` | Bind IPv4 address such as `127.0.0.1` or `0.0.0.0`. |
| `port` | TCP listen port, or `0` for an OS-assigned ephemeral port. |
| `workers` | Number of parallel SO_REUSEPORT event-loop workers. |

#### `describe`

```up
func describe() -> str
```

Returns a human-readable summary of the listen address and concurrency settings.

**Returns:** Formatted host, port, and worker count string.

#### `validate`

```up
func validate() -> str
```

Validates configuration bounds and returns an empty string when valid.

**Returns:** Empty string on success, or a diagnostic description on invalid settings.

### `RouteMeta`

```up
class RouteMeta
```

Metadata describing a registered HTTP route for introspection and upquery filtering.

#### Fields

| Field | Declaration |
| --- | --- |
| `id` | `id: int` |
| `method` | `method: str` |
| `pattern` | `pattern: str` |
| `tag` | `tag: str` |
| `priority` | `priority: int` |
| `isDynamic` | `isDynamic: bool` |

#### `init`

```up
func init(id: int, method: str, pattern: str, tag: str, priority: int, isDynamic: bool)
```

Constructs route metadata used by the router and route query helpers.

| Parameter | Description |
| --- | --- |
| `id` | Unique handler dispatch identifier. |
| `method` | Uppercase HTTP method verb. |
| `pattern` | URL path pattern such as `/users/:id`. |
| `tag` | Logical route group or documentation tag. |
| `priority` | Matching priority (higher values rank first). |
| `isDynamic` | True when the route contains `:param` or `*wildcard` segments. |

### `RequestRecord`

```up
class RequestRecord
```

Structured request telemetry record captured by access logging and metrics middleware.

#### Fields

| Field | Declaration |
| --- | --- |
| `method` | `method: str` |
| `path` | `path: str` |
| `status` | `status: int` |
| `latencyUs` | `latencyUs: int` |
| `bytesSent` | `bytesSent: int` |
| `cancelled` | `cancelled: bool` |

#### `init`

```up
func init(method: str, path: str, status: int, latencyUs: int, bytesSent: int, cancelled: bool)
```

Initializes a completed request telemetry record.

| Parameter | Description |
| --- | --- |
| `method` | HTTP method string. |
| `path` | Request path without query string. |
| `status` | HTTP response status code. |
| `latencyUs` | Total request processing latency in microseconds. |
| `bytesSent` | Total response payload bytes written. |
| `cancelled` | True if cooperative cancellation aborted the request. |

### `ServerStats`

```up
class ServerStats
```

Snapshot of aggregated server metrics across all workers.

#### Fields

| Field | Declaration |
| --- | --- |
| `totalRequests` | `totalRequests: int` |
| `activeConnections` | `activeConnections: int` |
| `totalBytesSent` | `totalBytesSent: int` |
| `cancelledRequests` | `cancelledRequests: int` |
| `rssBytes` | `rssBytes: int` |

#### `init`

```up
func init(totalRequests: int, activeConnections: int, totalBytesSent: int, cancelledRequests: int, rssBytes: int)
```

Initializes a server statistics snapshot.

| Parameter | Description |
| --- | --- |
| `totalRequests` | Cumulative handled requests. |
| `activeConnections` | Currently open client sockets. |
| `totalBytesSent` | Cumulative response bytes sent. |
| `cancelledRequests` | Requests terminated by timeout or disconnect. |
| `rssBytes` | Current process resident set size in bytes. |

## Functions

### `parseHttpMethod`

```up
func parseHttpMethod(verb: str) -> HttpMethod
```

Converts an uppercase HTTP method string into an HttpMethod enum value.

| Parameter | Description |
| --- | --- |
| `verb` | Method string such as `GET` or `POST`. |

**Returns:** Matching HttpMethod enum variant.

**Example:**

```up
m = parseHttpMethod("GET")
```

### `statusReason`

```up
func statusReason(code: int) -> str
```

Returns the canonical RFC 9110 reason phrase for an HTTP status code.

| Parameter | Description |
| --- | --- |
| `code` | Numeric HTTP status code. |

**Returns:** Reason phrase such as `OK` or `Not Found`.

**Example:**

```up
reason = statusReason(404)
```

### `mimeTypeForPath`

```up
func mimeTypeForPath(filePath: str) -> str
```

Resolves an RFC-compliant MIME Content-Type string from a file path or extension.

| Parameter | Description |
| --- | --- |
| `filePath` | File path or extension string such as `index.html` or `.json`. |

**Returns:** MIME media type string defaulting to `application/octet-stream`.

**Example:**

```up
ct = mimeTypeForPath("/assets/app.js")
```

