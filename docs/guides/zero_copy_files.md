# Static Files, SPA Hosting & Zero-Copy Serving

`uplift` serves static assets directly from the kernel page cache with `sendfile(2)`, hot-file memory caching, automatic `ETag` `304` conditional caching, HTTP `Range` `206` streaming, SPA `index.html` fallback routing, and strict path traversal protection.

## 1. Serving Static Assets in `UpliftApp`

Mount a directory under a URL prefix using `.useStatic(prefix, dir)`:

```up
import UpliftApp from uplift.app.app

UpliftApp()
    .workers(4)
    .useStatic("/static", "./public")
    .useSecurityHeaders()
    .listen("127.0.0.1", 8080)
```

When native TLS (`.useTls(...)`) is enabled, static files are automatically streamed and encrypted through `TlsConn.writeHttpResponse` instead of plaintext `sendfile(2)`.

## 2. Hosting Single-Page Applications (SPA) with Fallback

Mount a built SPA bundle (React, Vue, Svelte, Wrapup, etc.) with `.useStaticSpa(primaryDir, fallbackDir)`:

```up
UpliftApp()
    .workers(4)
    .useStaticSpa("./web/dist", "./web/fallback-dist")
    .useSecurityHeaders()
    .listen("0.0.0.0", 8080)
```

How `useStaticSpa` works:

- Serves matching files under `primaryDir` with automatic MIME detection (including `.webmanifest`, `.woff2`, `.woff`, `.ttf`, `.wasm`, `.svg`).
- Falls back to `index.html` for client-side routes outside `/api/*` (for example `/dashboard/settings`).
- If `primaryDir` is missing or empty during a rolling asset deployment, automatically fails over to `fallbackDir`.
- Sets `Cache-Control: public, max-age=31536000, immutable` on hashed static assets and `Cache-Control: no-cache` on `.html` and `.webmanifest` entrypoints, paired with `ETag` `304 Not Modified`.

## 3. Standalone Static File Server (CLI or `UpliftServer`)

Serve a directory directly from the CLI (over HTTP or native HTTPS):

```bash
# HTTP
uplift serve --port 8081 --static ./public

# Native HTTPS with CORS and compression
uplift serve --port 8443 --tls-cert ./certs/fullchain.pem --tls-key ./certs/privkey.pem --static ./public --cors "*" --compress
```

Or programmatically with `newHttpServer`:

```up
import newHttpServer from uplift.runtime.server

with newHttpServer("127.0.0.1", 8081, 4) as srv {
    srv.config.staticRoot = "./public"
    srv.bind()
    srv.serveBlocking(true)
}
```

## 4. Programmatic Downloads & Inline Files in Handlers

Inside any route handler:

- `c.file(path)` — zero-copy `sendfile(2)` response.
- `c.sendFile(rootDir, relPath)` — path-traversal-safe static streaming with `ETag` and `Range`.
- `c.download(path, filename)` — sets `Content-Disposition: attachment; filename="..."` with header-injection sanitization.

```up
@get("/downloads/invoice")
func downloadInvoice(c: Context) -> nil {
    c.download("./storage/inv-2026.pdf", "invoice-2026.pdf")
}
```

## 5. Built-In Capabilities & Verification

- **Path Traversal Guard**: rejects `..`, null bytes, and backslashes before touching the filesystem (`403 Forbidden`).
- **Kernel `sendfile(2)` & Hot File Cache**: caches hot files under 256 KiB in worker memory for single-syscall writes and streams larger files directly from kernel page cache via `net.sendFileFd`.
- **ETag Conditional Caching**: computes weak ETags and replies `304 Not Modified` with zero body bytes when `If-None-Match` matches.
- **Byte-Range Downloads (`206 Partial Content`)**: parses `Range: bytes=start-end`, returns `416 Range Not Satisfiable` on invalid ranges, and streams only the requested slice.

Verify ETag and Range behavior with `curl`:

```bash
# Fetch file and inspect ETag
curl -i http://127.0.0.1:8081/static/app.js

# Conditional 304 Not Modified
curl -i -H 'If-None-Match: W/"..."' http://127.0.0.1:8081/static/app.js

# Partial Content 206 byte range (first 64 bytes)
curl -i -H 'Range: bytes=0-63' http://127.0.0.1:8081/static/video.bin
```

See the runnable example in [examples/03_static_files.up](../../examples/03_static_files.up).

## API Reference

- Module Reference: [docs/api/runtime_static_files.md](../api/runtime_static_files.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
