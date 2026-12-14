# SSE & Sockets

Beyond HTTP/1.1 REST and static files, `uplift` handles long-lived Server-Sent Events streams, RFC 6455 WebSockets, raw TCP echo, and UDP datagrams.

## Server-Sent Events with `side` Coroutines

`src/protocol/sse.up` produces SSE frames lazily inside a stackful `side` coroutine (`sseEventGenerator`). Each `yield` suspends the producer and hands one formatted frame (`id:`, `event:`, `data:`) to the socket pump (`pumpSseSideStream`), which checks cooperative cancellation and socket disconnect status before writing.

```up
import sseEventGenerator from protocol.sse

stream = side sseEventGenerator("metrics", 5, 1)
while !stream.done() {
    frame = down stream
    if len(frame) > 0 {
        print(frame.trim())
    }
}
```

When running the HTTP server, request `GET /events?count=10` to consume a live `text/event-stream` response:

```bash
curl -N "http://127.0.0.1:8080/events?count=10"
```

See [examples/04_sse_stream.up](../../examples/04_sse_stream.up).

## RFC 6455 WebSockets

HTTP workers automatically handle `Upgrade: websocket` requests on `/ws`:

1. `wsHandshakeResponse` computes `Base64(SHA-1(Sec-WebSocket-Key + GUID))` using `crypto.sha1B64` and returns `101 Switching Protocols`.
2. The connection switches in place from HTTP mode (`mode = 1`) to WebSocket mode (`mode = 3`) inside the worker's O(1) fd-indexed state table without migrating threads.
3. Complete masked Text/Binary (`0x1`/`0x2`) frames (including coalesced multi-frame reads) run through `net.wsEchoFd`, performing 64-bit XOR unmasking and single-syscall `MSG_NOSIGNAL` transmission directly across thread-local buffers with zero heap allocations. Partial frames, unmasked frames, Close (`0x8`), and Ping (`0x9`) -> Pong (`0xA`) control frames fall back losslessly via `net.lastReadBuf()` to `wsDecodeFrame`.

## Multi-Worker Socket Balancing and Raw TCP Echo Mode

Multi-worker `UpliftServer` instances use a non-blocking round-robin acceptor dispatching accepted descriptors across lock-free per-worker `asyncio.fdq*` queues with `eventfd` wakeups and adaptive non-blocking hot polling. This guarantees exact `1/N` persistent connection distribution across workers without `SO_REUSEPORT` hash skew.

For low-level socket workloads without HTTP framing overhead, launch `uplift` in raw TCP echo mode (`net.echoOnceFd` zero-alloc direct echo):

```up
import newTcpEchoServer from runtime.server

srv = newTcpEchoServer("127.0.0.1", 9000, 4)
srv.bind()
srv.serveBlocking(true)
srv.release()
```

Or via the CLI:

```bash
./uplift serve --mode tcp --port 9000 --workers 4
echo "hello uplift" | nc -q 1 127.0.0.1 9000
```

See [examples/05_websocket_tcp.up](../../examples/05_websocket_tcp.up).

## API Reference

- Module Reference: [docs/api/protocol_sse.md](../api/protocol_sse.md) and [docs/api/protocol_socket.md](../api/protocol_socket.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
