# Module `runtime.static_files`

Source: `src/runtime/static_files.up`

Zero-copy static file server using kernel sendfile(2) with path traversal protection, ETag conditional caching, HTTP Range partial content, and HEAD support.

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

## Functions

### `sanitizeStaticPath`

```up
func sanitizeStaticPath(rootDir: str, relPath: str) -> str
```

Sanitizes an untrusted URL sub-path against `rootDir`, rejecting directory traversal (`..`, backslashes, or null bytes).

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

Computes a lightweight deterministic weak ETag for a static file path and byte length.

| Parameter | Description |
| --- | --- |
| `resolvedPath` | Full path on disk. |
| `fileSize` | File size in bytes. |

**Returns:** Quoted weak ETag string such as `W/"a1b2c3d4-1024"`.

### `serveStaticFileZeroCopy`

```up
func serveStaticFileZeroCopy(clientFd: int, req: HttpRequest, rootDir: str, relPath: str) -> StaticServeResult
```

Serves a static file directly from disk to `clientFd` using zero-copy `sendfile(2)` while preserving HTTP/1.1 Keep-Alive.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client TCP socket descriptor. |
| `req` | Parsed HTTP request (supporting `HEAD`, `If-None-Match`, and `Range`). |
| `rootDir` | Static root directory. |
| `relPath` | Relative path inside `rootDir`. |

**Returns:** StaticServeResult containing status code, payload bytes transmitted, and zero-copy indicator.

