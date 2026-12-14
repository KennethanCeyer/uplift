# Examples

Each example is self-contained and runs directly with `up run` from the repository root.

| # | File | Topic | Run |
| --- | --- | --- | --- |
| 01 | [01_hello_rest.up](./01_hello_rest.up) | Multi-worker REST API, params, JSON | `up run examples/01_hello_rest.up` |
| 02 | [02_routing_middleware.up](./02_routing_middleware.up) | Router, `upquery`, middleware chain | `up run examples/02_routing_middleware.up` |
| 03 | [03_static_files.up](./03_static_files.up) | Zero-copy `sendfile`, ETag, Range | `up run examples/03_static_files.up` |
| 04 | [04_sse_stream.up](./04_sse_stream.up) | `side` coroutine SSE streaming | `up run examples/04_sse_stream.up` |
| 05 | [05_websocket_tcp.up](./05_websocket_tcp.up) | Raw TCP echo and RFC 6455 WebSocket | `up run examples/05_websocket_tcp.up` |
| 06 | [06_cancellation.up](./06_cancellation.up) | Hierarchical tokens and deadlines | `up run examples/06_cancellation.up` |
| 07 | [07_mvc_rest_openapi.up](./07_mvc_rest_openapi.up) | Declarative `@Controller` MVC REST & OpenAPI 3.1.0 | `UP_PATH=src up run examples/07_mvc_rest_openapi.up` |

## Quick Verification

The non-blocking examples (`02`, `04`, `06`, `07`) run to completion and exit immediately:

```bash
up run examples/02_routing_middleware.up
up run examples/04_sse_stream.up
up run examples/06_cancellation.up
UP_PATH=src up run examples/07_mvc_rest_openapi.up
```

The server examples (`01`, `03`, `05`, and `04 --serve`) print exact `curl` or `nc` test commands on startup and shut down cleanly on `Ctrl+C` (`SIGINT`).
