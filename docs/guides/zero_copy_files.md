# Zero-Copy Parsing & File Serving

`uplift` minimizes heap copies across both request parsing and response transmission by combining `StrSpan` views, vectored `writev2`, and kernel `sendfile(2)`.

## Request Parsing with `StrSpan`

`src/protocol/http_parser.up` scans the raw socket buffer with borrowed `StrSpan` slices (`raw.readN(off, n)`) using `indexOfByte` and `eqStr` without allocating intermediate line arrays. `up`'s borrow checker verifies statically that `StrSpan` views never escape their lexical scope.

## Vectored Response Writes (`writev2`)

`HttpResponse.writeToFd` and `fastWriteJson` transmit formatted HTTP headers and the payload buffer in a single kernel `writev` call (`net.writev2Fd`), avoiding header+body string concatenation on hot REST paths.

## Static File Serving (`sendfile`)

Set `srv.config.staticRoot` (or pass `--static <dir>` to the CLI) to serve files under `/static/*`:

```up
import newHttpServer from runtime.server

srv = newHttpServer("127.0.0.1", 8081, 4)
srv.config.staticRoot = "./public"
srv.bind()
srv.serveBlocking(true)
srv.release()
```

### Features Built Into `src/runtime/static_files.up`

- **Path Traversal Guard**: rejects `..`, null bytes, and backslashes before touching the filesystem (`400 Bad Request`).
- **Kernel `sendfile(2)`**: transfers file bytes directly from the kernel page cache to the client socket descriptor (`net.sendFileFd`) without copying the file into user-space memory.
- **ETag Conditional Caching**: computes weak ETags from file size and path; matching `If-None-Match` requests return `304 Not Modified` with zero body bytes.
- **HTTP Range (`206 Partial Content`)**: parses `Range: bytes=start-end`, validates bounds (`416 Range Not Satisfiable` on invalid ranges), and streams only the requested byte slice via `sendFileFd(clientFd, fileFd, start, count)`.
- **MIME Detection**: maps common web extensions (`.html`, `.css`, `.js`, `.json`, `.svg`, `.png`, `.txt`, `.wasm`, `.bin`) via `str.mimeType()` receiver extension.

See the self-contained runnable example in [examples/03_static_files.up](../../examples/03_static_files.up).

## API Reference

- Module Reference: [docs/api/runtime_static_files.md](../api/runtime_static_files.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
