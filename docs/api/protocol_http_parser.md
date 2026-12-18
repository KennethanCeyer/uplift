# Module `protocol.http_parser`

Source: `src/protocol/http_parser.up`

Zero-copy HTTP/1.1 request parser powered by StrSpan and readN views with support for Keep-Alive, Content-Length, Transfer-Encoding chunked, Range, and URL query decoding.

## Classes

### `ChunkedResult`

```up
class ChunkedResult
```

Result of decoding an HTTP/1.1 Transfer-Encoding chunked body.

#### Fields

| Field | Declaration |
| --- | --- |
| `complete` | `complete: bool` |
| `valid` | `valid: bool` |
| `body` | `body: str` |
| `consumedBytes` | `consumedBytes: int` |

#### `init`

```up
func init(complete: bool, valid: bool, body: str, consumedBytes: int)
```

Initializes a chunked decode result.

| Parameter | Description |
| --- | --- |
| `complete` | True when the terminating `0\r\n\r\n` chunk was received. |
| `valid` | True when chunk framing syntax is well-formed. |
| `body` | Decoded payload bytes. |
| `consumedBytes` | Number of raw bytes consumed starting from body offset. |

### `HttpRequest`

```up
class HttpRequest
```

Parsed HTTP/1.1 request carrying metadata, headers, query parameters, path parameters, and body payload.

#### Fields

| Field | Declaration |
| --- | --- |
| `valid` | `valid: bool` |
| `complete` | `complete: bool` |
| `consumedBytes` | `consumedBytes: int` |
| `method` | `method: str` |
| `path` | `path: str` |
| `rawQuery` | `rawQuery: str` |
| `version` | `version: str` |
| `headers` | `headers: Map<str,str>` |
| `queryParams` | `queryParams: Map<str,str>` |
| `params` | `params: Map<str,str>` |
| `body` | `body: str` |
| `contentLength` | `contentLength: int` |
| `keepAlive` | `keepAlive: bool` |
| `isChunked` | `isChunked: bool` |
| `isWebSocketUpgrade` | `isWebSocketUpgrade: bool` |
| `wsKey` | `wsKey: str` |
| `hasRange` | `hasRange: bool` |
| `rangeStart` | `rangeStart: int` |
| `rangeEnd` | `rangeEnd: int` |
| `rangeIsSuffix` | `rangeIsSuffix: bool` |
| `rangeInvalid` | `rangeInvalid: bool` |
| `payloadTooLarge` | `payloadTooLarge: bool` |
| `requestId` | `requestId: str` |
| `cancelHandle` | `cancelHandle: int` |

#### `init`

```up
func init()
```

Constructs an empty HttpRequest with safe defaults.

#### `headerOr`

```up
func headerOr(name: str, fallback: str) -> str
```

Looks up a request header using lowercase normalized keys, returning a fallback if absent.

| Parameter | Description |
| --- | --- |
| `name` | Header name (case-insensitive). |
| `fallback` | Default string returned when header is not present. |

**Returns:** Header value or `fallback`.

#### `queryOr`

```up
func queryOr(name: str, fallback: str) -> str
```

Looks up a decoded URL query parameter by name, returning a fallback if absent.

| Parameter | Description |
| --- | --- |
| `name` | Query parameter key. |
| `fallback` | Default value when key is missing. |

**Returns:** Decoded query value or `fallback`.

#### `paramOr`

```up
func paramOr(name: str, fallback: str) -> str
```

Looks up a matched dynamic route parameter by name, returning a fallback if absent.

| Parameter | Description |
| --- | --- |
| `name` | Parameter name without leading colon. |
| `fallback` | Default value when key is missing. |

**Returns:** Matched path parameter or `fallback`.

#### `lastEventId`

```up
func lastEventId() -> int
```

Parses the client `Last-Event-ID` header into a non-negative integer sequence number (`0` when absent or invalid).

**Returns:** Parsed `Last-Event-ID` sequence number, or `0`.

#### `acceptsEventStream`

```up
func acceptsEventStream() -> bool
```

Returns true if the request `Accept` header permits `text/event-stream` responses.

**Returns:** True when `Accept` contains `text/event-stream` or wildcard `*/*`.

## Functions

### `hexDigitValue`

```up
func hexDigitValue(b: int) -> int
```

Converts an ASCII hex digit byte into its numeric value 0..15, or -1 if invalid.

| Parameter | Description |
| --- | --- |
| `b` | ASCII byte code. |

**Returns:** Integer value 0..15, or -1 for non-hex bytes.

### `urlDecode`

```up
func urlDecode(input: str) -> str
```

Decodes a percent-encoded URL component (`%XX` and `+` as space) using zero-copy span scanning.

| Parameter | Description |
| --- | --- |
| `input` | Encoded URL string. |

**Returns:** Decoded UTF-8 string.

**Example:**

```up
decoded = urlDecode("hello%20world+ok")
```

### `parseQueryString`

```up
func parseQueryString(rawQuery: str) -> Map<str,str>
```

Parses an HTTP query string (`a=1&b=hello%20world`) into a decoded key-value map.

| Parameter | Description |
| --- | --- |
| `rawQuery` | Raw query string without leading `?`. |

**Returns:** Map of decoded query keys to decoded values.

### `parseStrictNonNegInt`

```up
func parseStrictNonNegInt(raw: str) -> int
```

Parses an ASCII decimal string containing only digits `0`..`9` into a non-negative integer.

| Parameter | Description |
| --- | --- |
| `raw` | Input digit string. |

**Returns:** Non-negative integer value, or `-1` when empty or containing non-digit bytes.

### `parseRangeHeader`

```up
func parseRangeHeader(val: str, req: HttpRequest)
```

Parses an RFC 9110 HTTP `Range: bytes=...` header supporting `start-end`, open-ended `start-`, and suffix `-length` forms.
Marks `req.rangeInvalid = true` for syntactically invalid byte ranges so static handlers return `416 Range Not Satisfiable`.

| Parameter | Description |
| --- | --- |
| `val` | Raw Range header string. |
| `req` | Request object to populate with `hasRange`, `rangeStart`, `rangeEnd`, `rangeIsSuffix`, and `rangeInvalid`. |

### `decodeChunkedBody`

```up
func decodeChunkedBody(raw: str, bodyOffset: int) -> ChunkedResult
```

Decodes an RFC 9112 chunked transfer-encoding payload starting at `bodyOffset`.

| Parameter | Description |
| --- | --- |
| `raw` | Full buffered HTTP wire data. |
| `bodyOffset` | Byte index immediately following `\r\n\r\n`. |

**Returns:** ChunkedResult indicating completion, validity, decoded body, and consumed bytes.

### `findHeaderEnd`

```up
func findHeaderEnd(sp: StrSpan) -> int
```

Finds the byte offset of the HTTP header terminator `\r\n\r\n` using zero-copy StrSpan scanning.

| Parameter | Description |
| --- | --- |
| `sp` | Zero-copy StrSpan view over the raw TCP receive buffer. |

**Returns:** Byte offset of the first `\r` in `\r\n\r\n`, or `-1` if incomplete.

### `isValidHeaderNameSpan`

```up
func isValidHeaderNameSpan(sp: StrSpan) -> bool
```

Validates that a raw HTTP header name contains only RFC 9110 tchar bytes (no whitespace, control chars, or CRLF).

| Parameter | Description |
| --- | --- |
| `sp` | Span containing the candidate header name. |

**Returns:** True if every byte is a valid HTTP token character.

### `isSafeHeaderValueSpan`

```up
func isSafeHeaderValueSpan(sp: StrSpan) -> bool
```

Validates that a raw HTTP header value contains no bare CR, LF, or NUL control bytes (prevents CRLF injection).

| Parameter | Description |
| --- | --- |
| `sp` | Span containing the candidate header value. |

**Returns:** True if free of CR, LF, and NUL bytes.

### `parseHttpHeaders`

```up
func parseHttpHeaders(sp: StrSpan, startPos: int, hdrEnd: int, req: HttpRequest) -> bool
```

Parses HTTP/1.1 header lines between `startPos` and `hdrEnd` with RFC 9112 request smuggling protections.
Rejects simultaneous `Content-Length` + `Transfer-Encoding`, conflicting duplicate `Content-Length`, obs-fold, whitespace before `:`, and CRLF/NUL injection.

| Parameter | Description |
| --- | --- |
| `sp` | Full zero-copy span over the raw request buffer. |
| `startPos` | Byte offset of the first header line. |
| `hdrEnd` | Byte offset of `\r\n\r\n`. |
| `req` | Destination HttpRequest to populate. |

**Returns:** True if all header lines are valid and non-conflicting.

### `parseHttpRequest`

```up
func parseHttpRequest(raw: str, maxBodyBytes: int) -> HttpRequest
```

Parses an HTTP/1.1 request from a raw buffer using zero-copy StrSpan and readN views.
Enforces RFC 9112 request smuggling protections (`CL`+`TE` rejection, duplicate `CL` mismatch, strict header syntax).

| Parameter | Description |
| --- | --- |
| `raw` | Raw bytes accumulated from a client socket. |
| `maxBodyBytes` | Maximum permitted request body length in bytes. |

**Returns:** Parsed HttpRequest indicating completeness, validity, and consumed byte length.

**Example:**

```up
req = parseHttpRequest("GET /health HTTP/1.1\r\nHost: localhost\r\n\r\n", 1048576)
```

