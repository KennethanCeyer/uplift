# Examples

Each example is self-contained and runs directly with `up run` from the repository root (no manual build step needed).

| # | File | Topic | Run |
| --- | --- | --- | --- |
| 01 | [01_hello_rest.up](./01_hello_rest.up) | Multi-worker REST API using `with` cleanup | `up run examples/01_hello_rest.up` |
| 02 | [02_routing_middleware.up](./02_routing_middleware.up) | Router, `upquery`, middleware chain | `up run examples/02_routing_middleware.up` |
| 03 | [03_static_files.up](./03_static_files.up) | Zero-copy `sendfile`, ETag, Range | `up run examples/03_static_files.up` |
| 04 | [04_sse_stream.up](./04_sse_stream.up) | `side` SSE streaming, topic pub/sub, `Last-Event-ID` | `up run examples/04_sse_stream.up` |
| 05 | [05_websocket_tcp.up](./05_websocket_tcp.up) | WebSocket room hub casts, join/leave, and raw TCP echo | `up run examples/05_websocket_tcp.up` |
| 06 | [06_cancellation.up](./06_cancellation.up) | Hierarchical tokens and deadlines with `with` | `up run examples/06_cancellation.up` |
| 07 | [07_mvc_rest_openapi.up](./07_mvc_rest_openapi.up) | Declarative `@routeGroup` MVC REST and OpenAPI 3.1.0 | `UP_PATH=src up run examples/07_mvc_rest_openapi.up` |

## Quick Verification

The non-blocking examples (`02`, `04`, `05`, `06`, `07`) run to completion and exit immediately:

```bash
up run examples/02_routing_middleware.up
up run examples/04_sse_stream.up
up run examples/05_websocket_tcp.up
up run examples/06_cancellation.up
UP_PATH=src up run examples/07_mvc_rest_openapi.up
```

The server examples (`01`, `03`, `04 --serve`, `05 --ws`, and `05 --tcp`) print ready-to-run `curl` or `nc` commands on startup and shut down cleanly on `Ctrl+C`.
