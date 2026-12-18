# Module `protocol.http_codec`

Source: `src/protocol/http_codec.up`

Zero-copy HTTP/1.1 response builder and single-syscall writev(2) wire serializer.

## Classes

### `ProblemFieldError`

```up
class ProblemFieldError
```

Structured per-field validation error item embedded inside an RFC 7807 `422 Unprocessable Entity` ProblemDetails response.

#### Fields

| Field | Declaration |
| --- | --- |
| `location` | `location: str` |
| `field` | `field: str` |
| `code` | `code: str` |
| `message` | `message: str` |

#### `init`

```up
func init(location: str, field: str, code: str, message: str)
```

Initializes a field-level validation error entry.

| Parameter | Description |
| --- | --- |
| `location` | Request section (`path`, `query`, `header`, or `body`). |
| `field` | Field or parameter name that failed validation. |
| `code` | Machine-readable validation error code (e.g. `required`, `min`, `pattern`). |
| `message` | Human-readable diagnostic explanation. |

### `ProblemDetails`

```up
class ProblemDetails
```

Structured RFC 7807 / RFC 9457 Problem Details payload builder for `application/problem+json` error responses.

#### Fields

| Field | Declaration |
| --- | --- |
| `typeUri` | `typeUri: str` |
| `title` | `title: str` |
| `statusCode` | `statusCode: int` |
| `detail` | `detail: str` |
| `instance` | `instance: str` |
| `requestId` | `requestId: str` |
| `extensions` | `extensions: Map<str,str>` |
| `fieldErrors` | `fieldErrors: List<ProblemFieldError>` |

#### `init`

```up
func init(statusCode: int, title: str, detail: str)
```

Creates a new RFC 7807 Problem Details record with default `type = "about:blank"`.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP status code (for example `400`, `404`, `413`, `422`, `429`, `500`). |
| `title` | Short human-readable summary of the problem type (defaults to `statusReason(statusCode)` when empty). |
| `detail` | Human-readable explanation specific to this occurrence. |

#### `withType`

```up
func withType(uri: str) -> ProblemDetails
```

Sets the RFC 7807 `type` URI reference identifying the problem type.

| Parameter | Description |
| --- | --- |
| `uri` | Problem type URI such as `https://uplift.uplang.dev/problems/rate-limit`. |

**Returns:** This `ProblemDetails` for fluent chaining.

#### `withInstance`

```up
func withInstance(inst: str) -> ProblemDetails
```

Sets the RFC 7807 `instance` URI reference (typically the request path).

| Parameter | Description |
| --- | --- |
| `inst` | Request URI or occurrence identifier. |

**Returns:** This `ProblemDetails` for fluent chaining.

#### `withRequestId`

```up
func withRequestId(rid: str) -> ProblemDetails
```

Attaches a correlation `requestId` (`X-Request-Id`) to the problem JSON payload.

| Parameter | Description |
| --- | --- |
| `rid` | Correlation request identifier. |

**Returns:** This `ProblemDetails` for fluent chaining.

#### `withExtension`

```up
func withExtension(key: str, val: str) -> ProblemDetails
```

Attaches a custom string extension member to the RFC 7807 JSON object.

| Parameter | Description |
| --- | --- |
| `key` | Extension member name. |
| `val` | Extension string value. |

**Returns:** This `ProblemDetails` for fluent chaining.

#### `withFieldError`

```up
func withFieldError(location: str, field: str, code: str, message: str) -> ProblemDetails
```

Appends a structured per-field validation error for RFC 7807 `422 Unprocessable Entity` responses.

| Parameter | Description |
| --- | --- |
| `location` | Parameter location (`path`, `query`, `header`, or `body`). |
| `field` | Field or parameter name. |
| `code` | Short machine-readable rule code. |
| `message` | Human-readable error explanation. |

**Returns:** This `ProblemDetails` for fluent chaining.

#### `toJson`

```up
func toJson() -> str
```

Serializes this Problem Details object into an RFC 7807 compliant JSON string.

**Returns:** Serialized `application/problem+json` body string.

#### `toResponse`

```up
func toResponse() -> HttpResponse
```

Converts this Problem Details record into a wire-ready `HttpResponse` with `Content-Type: application/problem+json; charset=utf-8`.

**Returns:** Configured `HttpResponse`.

### `HttpResponse`

```up
class HttpResponse
```

Fluent HTTP/1.1 response builder supporting zero-copy scatter-gather transmission, Keep-Alive, cookies, CORS, and static sendfile metadata.

#### Fields

| Field | Declaration |
| --- | --- |
| `statusCode` | `statusCode: int` |
| `contentTypeVal` | `contentTypeVal: str` |
| `body` | `body: str` |
| `keepAlive` | `keepAlive: bool` |
| `headerKeys` | `headerKeys: List<str>` |
| `headerVals` | `headerVals: List<str>` |
| `staticFilePath` | `staticFilePath: str` |
| `staticOffset` | `staticOffset: int` |
| `staticLength` | `staticLength: int` |
| `isHeadOnly` | `isHeadOnly: bool` |
| `isStreaming` | `isStreaming: bool` |

#### `init`

```up
func init()
```

Initializes a 200 OK HTTP/1.1 response with Keep-Alive enabled.

#### `status`

```up
func status(code: int) -> HttpResponse
```

Sets the numeric HTTP status code.

| Parameter | Description |
| --- | --- |
| `code` | Standard HTTP status code such as 200, 201, or 404. |

**Returns:** This response for fluent chaining.

#### `header`

```up
func header(key: str, val: str) -> HttpResponse
```

Appends a custom HTTP response header, neutralizing any embedded CR, LF, or NUL bytes against header injection.

| Parameter | Description |
| --- | --- |
| `key` | Header field name. |
| `val` | Header field value. |

**Returns:** This response for fluent chaining.

#### `hasHeader`

```up
func hasHeader(key: str) -> bool
```

Checks whether a custom response header with name `key` (case-insensitive) has already been set.

| Parameter | Description |
| --- | --- |
| `key` | Header field name. |

**Returns:** True if `key` exists in `headerKeys`.

#### `setHeader`

```up
func setHeader(key: str, val: str) -> HttpResponse
```

Sets or replaces an existing response header (case-insensitive), neutralizing CR/LF/NUL injection bytes.

| Parameter | Description |
| --- | --- |
| `key` | Header field name. |
| `val` | Header field value. |

**Returns:** This response for fluent chaining.

#### `contentType`

```up
func contentType(ct: str) -> HttpResponse
```

Sets the `Content-Type` header value, neutralizing any CR/LF/NUL bytes.

| Parameter | Description |
| --- | --- |
| `ct` | MIME media type string. |

**Returns:** This response for fluent chaining.

#### `text`

```up
func text(payload: str) -> HttpResponse
```

Configures a UTF-8 plain text response body.

| Parameter | Description |
| --- | --- |
| `payload` | Response text string. |

**Returns:** This response for fluent chaining.

#### `json`

```up
func json(payload: str) -> HttpResponse
```

Configures an `application/json` response body.

| Parameter | Description |
| --- | --- |
| `payload` | Pre-serialized JSON string. |

**Returns:** This response for fluent chaining.

#### `html`

```up
func html(payload: str) -> HttpResponse
```

Configures a UTF-8 HTML response body.

| Parameter | Description |
| --- | --- |
| `payload` | HTML document string. |

**Returns:** This response for fluent chaining.

#### `file`

```up
func file(filePath: str, byteLen: int) -> HttpResponse
```

Configures a binary-safe kernel zero-copy file response streamed via `sendfile(2)`.

| Parameter | Description |
| --- | --- |
| `filePath` | Path to an existing readable file on disk. |
| `byteLen` | Exact file byte length (`-1` to query automatically via `openReadFd`/`fileSizeFd`). |

**Returns:** This response for fluent chaining.

#### `fileRange`

```up
func fileRange(filePath: str, offset: int, byteLen: int) -> HttpResponse
```

Configures a byte-range zero-copy file slice response streamed via `sendfile(2)` (for `206 Partial Content`).

| Parameter | Description |
| --- | --- |
| `filePath` | Path to an existing readable file on disk. |
| `offset` | Starting byte offset within the file. |
| `byteLen` | Number of bytes to transmit starting at `offset`. |

**Returns:** This response for fluent chaining.

#### `problem`

```up
func problem(code: int, title: str, detail: str) -> HttpResponse
```

Configures an RFC 7807 `application/problem+json` structured error response.

| Parameter | Description |
| --- | --- |
| `code` | HTTP error status code. |
| `title` | Short human-readable summary of the problem type. |
| `detail` | Specific explanation for this error occurrence. |

**Returns:** This response for fluent chaining.

#### `problemDetails`

```up
func problemDetails(pd: ProblemDetails) -> HttpResponse
```

Populates this response from a structured `ProblemDetails` object with `application/problem+json` content type.

| Parameter | Description |
| --- | --- |
| `pd` | Populated `ProblemDetails` instance. |

**Returns:** This response for fluent chaining.

#### `noContent`

```up
func noContent() -> HttpResponse
```

Configures a `204 No Content` empty response.

**Returns:** This response for fluent chaining.

#### `accepted`

```up
func accepted(payload: str) -> HttpResponse
```

Configures a `202 Accepted` JSON response body for asynchronous operations.

| Parameter | Description |
| --- | --- |
| `payload` | Pre-serialized JSON string. |

**Returns:** This response for fluent chaining.

#### `eventStream`

```up
func eventStream(payload: str) -> HttpResponse
```

Configures a `text/event-stream` SSE response payload with `Cache-Control: no-cache` and `X-Accel-Buffering: no`.

| Parameter | Description |
| --- | --- |
| `payload` | Wire-formatted SSE frame sequence. |

**Returns:** This response for fluent chaining.

#### `redirect`

```up
func redirect(location: str, code: int) -> HttpResponse
```

Configures an HTTP redirect response to `location`.

| Parameter | Description |
| --- | --- |
| `location` | Destination URL or path. |
| `code` | Redirect status code such as 301 or 302. |

**Returns:** This response for fluent chaining.

#### `cookie`

```up
func cookie(name: str, val: str, attrs: str) -> HttpResponse
```

Appends a `Set-Cookie` response header.

| Parameter | Description |
| --- | --- |
| `name` | Cookie name. |
| `val` | Cookie value. |
| `attrs` | Additional cookie attributes such as `Path=/; HttpOnly`. |

**Returns:** This response for fluent chaining.

#### `cors`

```up
func cors(origin: str) -> HttpResponse
```

Appends standard CORS headers permitting `origin`.

| Parameter | Description |
| --- | --- |
| `origin` | Allowed origin value such as `*` or `https://example.com`. |

**Returns:** This response for fluent chaining.

#### `etag`

```up
func etag(tag: str) -> HttpResponse
```

Sets the `ETag` validator header for conditional caching.

| Parameter | Description |
| --- | --- |
| `tag` | ETag value including quotes if desired. |

**Returns:** This response for fluent chaining.

#### `altSvcH3`

```up
func altSvcH3(port: int, maxAgeSec: int) -> HttpResponse
```

Appends an RFC 7838 `Alt-Svc` header advertising HTTP/3 (`h3`) over UDP `port`.

| Parameter | Description |
| --- | --- |
| `port` | UDP port serving HTTP/3 / QUIC v1. |
| `maxAgeSec` | Cache duration in seconds (default 86400 when <= 0). |

**Returns:** This response for fluent chaining.

#### `setKeepAlive`

```up
func setKeepAlive(enabled: bool) -> HttpResponse
```

Configures whether the underlying TCP connection remains open after sending this response.

| Parameter | Description |
| --- | --- |
| `enabled` | True for HTTP/1.1 Keep-Alive, false for `Connection: close`. |

**Returns:** This response for fluent chaining.

#### `formatHeaderBlock`

```up
func formatHeaderBlock(contentLen: int) -> str
```

Formats the HTTP/1.1 status line and response headers into a wire-ready header block.

| Parameter | Description |
| --- | --- |
| `contentLen` | Exact body byte length to advertise in `Content-Length`. |

**Returns:** Wire-formatted header string terminated by `\r\n\r\n`.

#### `writeToFd`

```up
func writeToFd(fd: int) -> int
```

Writes response headers and body to a client socket using a single zero-copy `writev(2)` syscall.

| Parameter | Description |
| --- | --- |
| `fd` | Client TCP socket file descriptor. |

**Returns:** Total bytes written, or negative on socket error.

## Functions

### `sanitizeHttpHeaderName`

```up
func sanitizeHttpHeaderName(raw: str) -> str
```

Strips CR, LF, NUL, and invalid token bytes from an outbound HTTP header name to prevent CRLF header injection.

| Parameter | Description |
| --- | --- |
| `raw` | Candidate header name string. |

**Returns:** Sanitized header name containing only safe RFC 9110 tchar bytes.

### `sanitizeHttpHeaderValue`

```up
func sanitizeHttpHeaderValue(raw: str) -> str
```

Strips CR (`\r`), LF (`\n`), and NUL (`\0`) bytes from an outbound HTTP header value to prevent HTTP response splitting.

| Parameter | Description |
| --- | --- |
| `raw` | Candidate header value string. |

**Returns:** Sanitized single-line header value string.

### `toHexLower`

```up
func toHexLower(n: int) -> str
```

Converts a non-negative integer into lowercase hexadecimal for HTTP chunked framing.

| Parameter | Description |
| --- | --- |
| `n` | Non-negative byte count. |

**Returns:** Lowercase hexadecimal string.

### `encodeHttpChunk`

```up
func encodeHttpChunk(data: str) -> str
```

Encodes a data payload as a single RFC 9112 HTTP/1.1 chunked transfer frame.

| Parameter | Description |
| --- | --- |
| `data` | Payload bytes for this chunk. |

**Returns:** Wire-formatted chunk `<hex>\r\n<data>\r\n`.

### `finalHttpChunk`

```up
func finalHttpChunk() -> str
```

Returns the RFC 9112 terminating empty chunk sequence `0\r\n\r\n`.

**Returns:** Terminating chunk frame string.

### `fastWriteJson`

```up
func fastWriteJson(fd: int, jsonBody: str, keepAlive: bool) -> int
```

Builds a pre-formatted 200 OK JSON response directly into a socket using single-syscall `writev(2)` for maximum REST throughput.

| Parameter | Description |
| --- | --- |
| `fd` | Client socket descriptor. |
| `jsonBody` | Pre-formatted JSON body string. |
| `keepAlive` | True for Keep-Alive, false for `Connection: close`. |

**Returns:** Total bytes written, or negative on error.

