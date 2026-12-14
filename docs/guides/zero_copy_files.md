# Static Files & Zero-Copy Serving

`uplift` serves static assets directly from the kernel page cache with `sendfile(2)`, automatic `ETag` caching, HTTP `Range` requests, and built-in path traversal protection.

## Serving a Directory

Point `srv.config.staticRoot` (or `--static ./public` in the CLI) at your asset folder:

```up
import newHttpServer from uplift.runtime.server

with newHttpServer("127.0.0.1", 8081, 4) as srv {
    srv.config.staticRoot = "./public"
    srv.bind()
    srv.serveBlocking(true)
}
```

Or via the CLI:

```bash
uplift serve --port 8081 --static ./public
```

## Built-In Capabilities

- **Path Traversal Guard**: rejects `..`, null bytes, and backslashes before touching the filesystem (`403 Forbidden`).
- **Kernel `sendfile(2)` & Hot File Cache**: caches frequently accessed static files under 256 KiB in memory for single-call writes and streams larger files directly from kernel page cache via `net.sendFileFd`.
- **ETag Conditional Caching**: computes weak ETags and replies `304 Not Modified` with zero body bytes when `If-None-Match` matches.
- **Byte-Range Downloads (`206 Partial Content`)**: parses `Range: bytes=start-end`, returns `416 Range Not Satisfiable` on invalid ranges, and streams only the requested slice.
- **MIME Detection**: detects common web extensions (`.html`, `.css`, `.js`, `.json`, `.svg`, `.png`, `.txt`, `.wasm`, `.bin`) automatically.

See the runnable example in [examples/03_static_files.up](../../examples/03_static_files.up).

## API Reference

- Module Reference: [docs/api/runtime_static_files.md](../api/runtime_static_files.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
