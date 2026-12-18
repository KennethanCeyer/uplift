# Module `runtime.static_files`

Source: `src/runtime/static_files.up`

Zero-copy static file server using kernel sendfile(2), MSG_MORE header coalescing, worker-local open-file caching, path traversal protection, ETag conditional caching, and HTTP Range support.

## Classes

### `StaticServeResult`

```up
class StaticServeResult
```

Result of serving a static file request over a client socket.

#### Fields

| Field | Declaration |
| --- | --- |
| `statusCode` | `statusCode: int` |
| `bytesSent` | `bytesSent: int` |
| `servedZeroCopy` | `servedZeroCopy: bool` |

#### `init`

```up
func init(statusCode: int, bytesSent: int, servedZeroCopy: bool)
```

Initializes a static file serve result.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP status code written to the client. |
| `bytesSent` | Total payload bytes transmitted. |
| `servedZeroCopy` | True when kernel `sendfile(2)` transferred the file payload. |

### `ByteRangeResult`

```up
class ByteRangeResult
```

Resolved RFC 9110 byte-range selection for static and media streaming responses (`200`, `206`, or `416`).

#### Fields

| Field | Declaration |
| --- | --- |
| `isPartial` | `isPartial: bool` |
| `unsatisfiable` | `unsatisfiable: bool` |
| `start` | `start: int` |
| `end` | `end: int` |
| `length` | `length: int` |
| `contentRange` | `contentRange: str` |

#### `init`

```up
func init(isPartial: bool, unsatisfiable: bool, start: int, end: int, length: int, contentRange: str)
```

Initializes a resolved byte-range result.

| Parameter | Description |
| --- | --- |
| `isPartial` | True when a valid partial `206` slice was selected. |
| `unsatisfiable` | True when the requested range cannot be satisfied (`416`). |
| `start` | Inclusive starting byte offset. |
| `end` | Inclusive ending byte offset (`-1` when empty or unsatisfiable). |
| `length` | Exact byte length to transmit. |
| `contentRange` | Formatted `Content-Range` header value (`bytes start-end/total` or `bytes */total`). |

### `CachedStaticFile`

```up
class CachedStaticFile
```

Cached open read-only file descriptor, pre-formatted HTTP/1.1 200 header blocks, and optional bounded hot-body buffer for a worker thread.

#### Fields

| Field | Declaration |
| --- | --- |
| `fd` | `fd: int` |
| `fileSize` | `fileSize: int` |
| `etag` | `etag: str` |
| `mime` | `mime: str` |
| `hdrKeepAlive` | `hdrKeepAlive: str` |
| `hdrClose` | `hdrClose: str` |
| `cachedBody` | `cachedBody: str` |
| `hasBody` | `hasBody: bool` |

#### `init`

```up
func init(fd: int, fileSize: int, etag: str, mime: str, hdrKeepAlive: str, hdrClose: str, cachedBody: str, hasBody: bool)
```

Initializes a cached static file descriptor record.

| Parameter | Description |
| --- | --- |
| `fd` | Open read-only file descriptor. |
| `fileSize` | File byte length. |
| `etag` | Deterministic weak ETag string. |
| `mime` | Detected MIME content type. |
| `hdrKeepAlive` | Pre-formatted HTTP/1.1 200 Keep-Alive header block. |
| `hdrClose` | Pre-formatted HTTP/1.1 200 Connection: close header block. |
| `cachedBody` | Optional cached payload for hot small files without embedded NUL bytes. |
| `hasBody` | True when `cachedBody` contains the complete exact file bytes. |

### `StaticFileCache`

```up
class StaticFileCache
```

Worker-local bounded open-file descriptor and hot-asset cache avoiding repeated openat/stat/close syscalls on static assets.

#### Fields

| Field | Declaration |
| --- | --- |
| `rootDir` | `rootDir: str` |
| `maxEntries` | `maxEntries: int` |
| `maxCacheBytes` | `maxCacheBytes: int` |
| `cachedBytes` | `cachedBytes: int` |
| `entries` | `entries: Map<str,CachedStaticFile>` |

#### `init`

```up
func init(rootDir: str, maxEntries: int)
```

Initializes a worker-local static file descriptor cache rooted at `rootDir`.

| Parameter | Description |
| --- | --- |
| `rootDir` | Static root directory path. |
| `maxEntries` | Maximum number of open file descriptors retained in this worker. |

#### `getOrOpen`

```up
func getOrOpen(relPath: str) -> CachedStaticFile
```

Looks up or opens `relPath` safely under `rootDir`, caching its open fd, pre-formatted 200 headers, and small hot payload bytes.

| Parameter | Description |
| --- | --- |
| `relPath` | Relative URL sub-path such as `/payload_64k.bin`. |

**Returns:** CachedStaticFile entry (with `fd < 0` on traversal or missing file).

#### `serveFastGet`

```up
func serveFastGet(clientFd: int, relPath: str, keepAlive: bool) -> int
```

Serves a standard GET static file directly from the worker cache using single-syscall `writev(2)` for hot small assets or `MSG_MORE` + `sendfile(2)` for large/binary assets.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `relPath` | Relative path under `rootDir`. |
| `keepAlive` | True to emit HTTP/1.1 Keep-Alive headers. |

**Returns:** HTTP status code sent (`200`, `403`, or `404`).

#### `closeAll`

```up
func closeAll()
```

Closes all cached open file descriptors when a worker shuts down.

## Functions

### `resolveByteRange`

```up
func resolveByteRange(req: HttpRequest, fileSize: int, etagVal: str) -> ByteRangeResult
```

Resolves an HTTP `Range` request against `fileSize` and optional `If-Range` ETag validation per RFC 9110 §14.
Supports `bytes=start-end`, open-ended `bytes=start-`, and suffix `bytes=-length` ranges required by Safari/iOS media players.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `fileSize` | Total byte size of the target file. |
| `etagVal` | Current resource ETag used for `If-Range` matching. |

**Returns:** `ByteRangeResult` describing full `200`, partial `206`, or unsatisfiable `416` framing.

### `hasUnsafePathChars`

```up
func hasUnsafePathChars(p: str) -> bool
```

Checks whether a candidate path contains NUL bytes, control chars, backslashes, or `..` traversal segments.

| Parameter | Description |
| --- | --- |
| `p` | Candidate path string. |

**Returns:** True if unsafe traversal/control characters are present.

### `sanitizeStaticPath`

```up
func sanitizeStaticPath(rootDir: str, relPath: str) -> str
```

Sanitizes an untrusted URL sub-path against `rootDir`, rejecting raw, percent-encoded (`%2e%2e%2f`, `%5c`, `%00`), and double-encoded directory traversal.

| Parameter | Description |
| --- | --- |
| `rootDir` | Canonical static root directory on disk. |
| `relPath` | Untrusted relative request path such as `/assets/app.js`. |

**Returns:** Safe resolved filesystem path, or empty string when traversal is detected.

**Example:**

```up
safe = sanitizeStaticPath("/srv/www", "/index.html")
```

### `computeStaticEtag`

```up
func computeStaticEtag(resolvedPath: str, fileSize: int) -> str
```

Computes a deterministic weak ETag for a static file using path, byte length, and content SHA-256 (for files up to 256 KiB).
Including content digest guarantees that same-size replacements such as SPA `index.html` asset-hash swaps never return stale `304 Not Modified`.

| Parameter | Description |
| --- | --- |
| `resolvedPath` | Full path on disk. |
| `fileSize` | File size in bytes. |

**Returns:** Quoted weak ETag string such as `W/"1671891098-1024-9f86d081884c7d65"`.

### `sendStaticHeaderAndFile`

```up
func sendStaticHeaderAndFile(clientFd: int, hdrStr: str, ffd: int, sendOff: int, sendLen: int) -> int
```

Sends HTTP response headers followed by file payload bytes from `ffd`, avoiding Linux-only `MSG_MORE` send flags on Windows.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client TCP socket descriptor. |
| `hdrStr` | Complete HTTP response header block ending in `\r\n\r\n`. |
| `ffd` | Open read-only file descriptor. |
| `sendOff` | Starting byte offset in `ffd`. |
| `sendLen` | Number of file payload bytes to transmit. |

**Returns:** Payload bytes transmitted, or `-1` on header write error.

### `serveStaticFileZeroCopy`

```up
func serveStaticFileZeroCopy(clientFd: int, req: HttpRequest, rootDir: str, relPath: str) -> StaticServeResult
```

Serves a static file directly from disk to `clientFd` using coalesced MSG_MORE + zero-copy `sendfile(2)` while preserving HTTP/1.1 Keep-Alive.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client TCP socket descriptor. |
| `req` | Parsed HTTP request (supporting `HEAD`, `If-None-Match`, and `Range`). |
| `rootDir` | Static root directory. |
| `relPath` | Relative path inside `rootDir`. |

**Returns:** StaticServeResult containing status code, payload bytes transmitted, and zero-copy indicator.

