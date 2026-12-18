# Module `app.static_spa`

Source: `src/app/static_spa.up`

Static directory and Single-Page Application (SPA) file serving with RFC 9110 `Accept-Ranges`, `Range` (`206`/`416`), `ETag`/`304`, `HEAD`, and path-traversal protection.

## Functions

### `appStaticMime`

```up
func appStaticMime(fullPath: str) -> str
```

Resolves MIME types including web manifest, web fonts, and audio/video streaming formats for SPA and static delivery.

| Parameter | Description |
| --- | --- |
| `fullPath` | Resolved file path on disk. |

**Returns:** MIME media type string.

### `applyStaticSecHeaders`

```up
func applyStaticSecHeaders(res: HttpResponse, enabled: bool)
```

Attaches hardened security headers to a static/SPA `HttpResponse` when enabled.

| Parameter | Description |
| --- | --- |
| `res` | Target `HttpResponse`. |
| `enabled` | True to attach HSTS, nosniff, DENY, Referrer-Policy, and Permissions-Policy. |

### `appPopulateStaticResponse`

```up
func appPopulateStaticResponse(req: HttpRequest, target: str, cc: str, securityHeaders: bool, res: HttpResponse, isTls: bool) -> bool
```

Populates an `HttpResponse` for a static or SPA file with full RFC 9110 `Accept-Ranges`, `Range` (`206`), `416`, `ETag`/`304`, and `HEAD` support.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `target` | Safe resolved file path on disk. |
| `cc` | Optional `Cache-Control` header directive (empty to omit). |
| `securityHeaders` | True to attach hardened security headers. |
| `res` | Target `HttpResponse` to populate. |
| `isTls` | True when executing over TLS (`fileRange` streaming); false slices into `res.body` for in-memory inspection. |

**Returns:** True if populated successfully, false if the file could not be opened.

### `spaCacheControl`

```up
func spaCacheControl(target: str, reqPath: str) -> str
```

Computes the Cache-Control policy for an SPA target file (no-cache for HTML/manifest, immutable for hashed assets).

| Parameter | Description |
| --- | --- |
| `target` | Resolved file path on disk. |
| `reqPath` | Original HTTP request path. |

**Returns:** Cache-Control header string.

### `appTryServeSpaFromRoot`

```up
func appTryServeSpaFromRoot(clientFd: int, req: HttpRequest, rootDir: str, securityHeaders: bool) -> bool
```

Attempts to serve an SPA file or `index.html` fallback from `rootDir` directly to `clientFd` via `sendfile(2)`.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `req` | Parsed HTTP request. |
| `rootDir` | Candidate SPA directory. |
| `securityHeaders` | True to attach hardened security headers. |

**Returns:** True if served (`200`, `206`, `304`, or `416`), false if `rootDir` lacks both target and `index.html`.

### `appTryServeSpaInProcess`

```up
func appTryServeSpaInProcess(req: HttpRequest, spaDir: str, spaFallbackDir: str, securityHeaders: bool, res: HttpResponse) -> bool
```

Attempts to populate `res` with an SPA file or `index.html` fallback from `spaDir` or `spaFallbackDir` for TLS / in-process execution.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `spaDir` | Primary SPA root directory. |
| `spaFallbackDir` | Optional fallback SPA root directory. |
| `securityHeaders` | True to attach hardened security headers. |
| `res` | Target `HttpResponse` to populate. |

**Returns:** True if an SPA target was resolved and populated.

